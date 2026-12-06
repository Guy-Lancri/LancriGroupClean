/* LinguAmigo — dictée micro continue (silence 7 s, 2e clic append).
   Usage : LADictee.init({ setMode: function(field, mode){} });
   Markup : .btn-micro[data-field], textarea.reponse[data-field], #mode_<field>, #oral-status
*/
(function (global) {
  var SILENCE_MS = 7000;
  var SR = global.SpeechRecognition || global.webkitSpeechRecognition;

  function init(opts) {
    opts = opts || {};
    var silenceMs = opts.silenceMs || SILENCE_MS;
    var setMode = opts.setMode || function () {};
    var statusEl = document.getElementById(opts.statusId || "oral-status");

    var activeField = null;
    var recognition = null;
    var wantListen = false;
    var finalParts = [];
    var silenceTimer = null;
    var fillingFromMic = false;
    var restartTimer = null;

    function setStatus(msg) {
      if (statusEl) statusEl.textContent = msg || "";
    }

    function clearSilenceTimer() {
      if (silenceTimer) {
        clearTimeout(silenceTimer);
        silenceTimer = null;
      }
    }

    function clearRestartTimer() {
      if (restartTimer) {
        clearTimeout(restartTimer);
        restartTimer = null;
      }
    }

    function setListeningUI(fieldId, on) {
      document.querySelectorAll(".btn-micro").forEach(function (b) {
        var f = b.getAttribute("data-field");
        if (on && f === fieldId) {
          b.textContent = "Stop micro";
          b.classList.add("listening");
        } else {
          b.textContent = "Répondre au micro";
          b.classList.remove("listening");
        }
      });
    }

    function writeField(fieldId, finalText, interimText) {
      var ta = document.getElementById(fieldId);
      if (!ta) return;
      fillingFromMic = true;
      var base = (finalText || "").trim();
      var interim = (interimText || "").trim();
      ta.value = interim ? (base ? base + " " + interim : interim) : base;
      fillingFromMic = false;
      setMode(fieldId, "oral");
    }

    function armSilenceStop() {
      clearSilenceTimer();
      silenceTimer = setTimeout(function () {
        if (wantListen) {
          setStatus("Silence prolongé — dictée arrêtée. Relancez le micro ou corrigez à l’écrit.");
          stopListening(true);
        }
      }, silenceMs);
    }

    function stopListening(fromSilence) {
      wantListen = false;
      clearSilenceTimer();
      clearRestartTimer();
      var field = activeField;
      if (recognition) {
        try {
          recognition.onend = null;
          recognition.stop();
        } catch (e) {}
        recognition = null;
      }
      setListeningUI(null, false);
      activeField = null;
      if (field && finalParts.length) {
        writeField(field, finalParts.join(" "), "");
      }
      if (!fromSilence) {
        setStatus("Micro arrêté. Vous pouvez corriger à l’écrit ou relancer.");
      }
    }

    function startListening(fieldId) {
      if (!SR) {
        setStatus("Micro non supporté — saisissez la réponse à l’écrit.");
        return;
      }
      if (wantListen && activeField === fieldId) {
        stopListening(false);
        return;
      }
      if (wantListen) stopListening(false);

      activeField = fieldId;
      wantListen = true;
      finalParts = [];
      var existing = ((document.getElementById(fieldId) || {}).value || "").trim();
      if (existing) finalParts.push(existing);

      function beginSession() {
        if (!wantListen || activeField !== fieldId) return;
        recognition = new SR();
        recognition.lang = "fr-FR";
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.maxAlternatives = 1;

        recognition.onresult = function (ev) {
          if (!wantListen || activeField !== fieldId) return;
          armSilenceStop();
          for (var i = ev.resultIndex; i < ev.results.length; i++) {
            var piece = (ev.results[i][0].transcript || "").trim();
            if (piece && ev.results[i].isFinal) finalParts.push(piece);
          }
          var interim = "";
          for (var j = ev.results.length - 1; j >= 0; j--) {
            if (!ev.results[j].isFinal) {
              interim = (ev.results[j][0].transcript || "").trim();
              break;
            }
          }
          writeField(fieldId, finalParts.join(" "), interim);
          setStatus(
            "Dictée en cours… Stop micro pour terminer (ou silence ~" +
              Math.round(silenceMs / 1000) +
              " s)."
          );
        };

        recognition.onerror = function (ev) {
          var err = (ev && ev.error) || "";
          if (err === "no-speech" || err === "aborted") return;
          if (err === "not-allowed") {
            setStatus("Micro refusé par le navigateur — répondez à l’écrit.");
            stopListening(false);
            return;
          }
          setStatus("Micro : " + err + " — vous pouvez continuer à l’écrit.");
        };

        recognition.onend = function () {
          recognition = null;
          if (!wantListen || activeField !== fieldId) return;
          clearRestartTimer();
          restartTimer = setTimeout(function () {
            if (wantListen && activeField === fieldId) {
              try {
                beginSession();
              } catch (e) {
                setStatus("Micro interrompu — relancez ou écrivez.");
                stopListening(false);
              }
            }
          }, 250);
        };

        try {
          recognition.start();
          setListeningUI(fieldId, true);
          armSilenceStop();
          setStatus(
            "Micro ouvert — un blanc court ne coupe plus. Stop micro pour finir (~" +
              Math.round(silenceMs / 1000) +
              " s silence)."
          );
        } catch (e) {
          setStatus("Impossible de démarrer le micro — répondez à l’écrit.");
          stopListening(false);
        }
      }

      beginSession();
    }

    document.querySelectorAll(".btn-micro").forEach(function (btn) {
      btn.addEventListener("click", function () {
        startListening(btn.getAttribute("data-field"));
      });
    });

    document.querySelectorAll("textarea.reponse").forEach(function (ta) {
      ta.addEventListener("input", function () {
        if (fillingFromMic) return;
        setMode(ta.getAttribute("data-field"), "saisie");
      });
    });

    return {
      isFillingFromMic: function () {
        return fillingFromMic;
      },
      stop: function () {
        stopListening(false);
      },
    };
  }

  global.LADictee = { init: init, SILENCE_MS: SILENCE_MS };
})(window);
