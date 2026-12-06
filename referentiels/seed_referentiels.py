from referentiels.models import (
    Langue,
    Pays,
    PaysLangue,
    TypeIdentification,
)


def seed_langues():
    """Initialisation des langues."""

    langues = [
        
        ("ca", "Catalan", "Català"),
        ("de", "Allemand", "Deutsch"),
        ("en", "Anglais", "English"),
        ("es", "Espagnol", "Español"),
        ("fr", "Français", "Français"),
        ("it", "Italien", "Italiano"),
        ("lb", "Luxembourgeois", "Lëtzebuergesch"),
        ("nl", "Néerlandais", "Nederlands"),      
        ("pt", "Portugais", "Português"),
        ("rm", "Romanche", "Rumantsch"),
      
    ]

    for code, nom, nom_local in langues:
        Langue.objects.update_or_create(
            code=code,
            defaults={
                "nom": nom,
                "nom_local": nom_local,
                "actif": True,
            },
        )

    print("Référentiel Langues chargé.")


def seed_pays():
    """Initialisation des pays."""

    pays = [
        ("AD", "AND", "Andorre", "Andorra", "NRT", "A-123456-Z", "NRT", "+376"),
        ("BE", "BEL", "Belgique", "België", "NISS", "99.12.31-279.35", "NISS", "+32"),
        ("CH", "CHE", "Suisse", "Schweiz", "AVS", "756.1234.5678.97", "AVS", "+41"),
        ("DE", "DEU", "Allemagne", "Deutschland", "IdNr", "12 345 678 901", "IdNr", "+49"),
        ("ES", "ESP", "Espagne", "España", "DNI/NIE", "12345678Z ou X1234567L", "DNI ou NIE", "+34"),
        ("FR", "FRA", "France", "France", "INSEE", "184 127 512 345 678", "INSEE", "+33"),
        ("GB", "GBR", "Royaume-Uni", "United Kingdom", "NINO", "QQ123456C", "National Insurance Number", "+44"),
        ("IT", "ITA", "Italie", "Italia", "Codice Fiscale", "RSSMRA85T10A562S", "Codice Fiscale", "+39"),
        ("LU", "LUX", "Luxembourg", "Lëtzebuerg", "Matricule", "1980010112345", "Matricule", "+352"),
        ("NL", "NLD", "Pays-Bas", "Nederland", "BSN", "123456782", "BSN", "+31"),
        ("PT", "PRT", "Portugal", "Portugal", "NIF", "123456789", "NIF", "+351"),
    ]
    
    codes = [p[0] for p in pays]
    Pays.objects.exclude(code_iso2__in=codes).delete()

    for (
    iso2,
    iso3,
    nom,
    nom_local,
    identifiant_officiel,
    masque_identifiant,
    regle_identifiant,
    prefixe_tel,
) in pays:
        Pays.objects.update_or_create(
            code_iso2=iso2,
            defaults={
            "code_iso3": iso3,
            "nom": nom,
            "nom_local": nom_local,
            "prefixe_tel": prefixe_tel,
            "identifiant_officiel": identifiant_officiel,
            "masque_identifiant": masque_identifiant,
            "regle_identifiant": regle_identifiant,
            "actif": True,
        },
    )

        print("Référentiel Pays chargé.")


def seed_pays_langues():
    """Association des langues officielles aux pays."""

    liens = {
        "AD": ["ca"],
        "BE": ["fr", "nl", "de"],
        "CH": ["de", "fr", "it", "rm"],
        "DE": ["de"],
        "ES": ["es"],
        "FR": ["fr"],
        "GB": ["en"],
        "IT": ["it"],
        "LU": ["lb", "fr", "de"],
        "NL": ["nl"],
        "PT": ["pt"],
    }
    for code_pays, codes_langues in liens.items():
        pays = Pays.objects.get(code_iso2=code_pays)

        PaysLangue.objects.filter(pays=pays).delete()

        for ordre, code_langue in enumerate(codes_langues, start=1):
            langue = Langue.objects.get(code=code_langue)

            PaysLangue.objects.create(
                pays=pays,
                langue=langue,
                officielle=True,
                ordre=ordre,
            )

    print("Référentiel PaysLangue chargé.")


def seed_type_identification():
    """Initialisation des types d'identification."""

    types_identification = [
        ("NIA", "Número d'Identificació Administrativa", ["AD"], "A-999999-Z", "A-123456-Z"),
        
        ("NISS", "Numéro d'identification de la sécurité sociale", ["BE"], "99.99.99-999.99", "85.07.15-123.45"),
        
        ("AVS", "Numéro AVS", ["CH"], "999.9999.9999.99", "756.1234.5678.97"),

        ("IdNr", "Steuerliche Identifikationsnummer", ["DE"], "99 999 999 999", "12 345 678 901"),

        ("DNI", "Documento Nacional de Identidad", ["ES"], "99999999A", "12345678Z"),
        ("NIE", "Número de Identidad de Extranjero", ["ES"], "A9999999A", "X1234567L"),

        ("INSEE", "Numéro d'inscription au répertoire", ["FR"], "999 999 999 999 999", "184 127 512 345 678"),

        ("NINO", "National Insurance Number", ["GB"], "AA 99 99 99 A", "QQ 12 34 56 A"),

        ("CF", "Codice Fiscale", ["IT"], "AAA AAA 99 A 99 A 999 A", "RSS MRA 85 T 10 A 562 S"),

        ("MAT", "Matricule national", ["LU"], "999 999 999 999 9", "198 507 151 234 5"),

        ("BSN", "Burgerservicenummer", ["NL"], "999 999 999", "123 456 782"),

        ("NIF", "Número de Identificação Fiscal", ["PT"], "999 999 999", "123 456 789"),
    ]


    for code, libelle, codes_pays, masque_saisie, placeholder in types_identification:
        type_identification, _ = TypeIdentification.objects.update_or_create(
            code=code,
            defaults={
                "libelle": libelle,
                "masque_saisie": masque_saisie,
                "placeholder": placeholder,
                "priorite": 1,
                "actif": True,
            },
        )

        type_identification.pays.set(
            Pays.objects.filter(code_iso2__in=codes_pays)
        )

    print("Référentiel TypeIdentification chargé.")


def main():
    print("=== Initialisation des référentiels LancriGroup ===")

    seed_langues()
    seed_pays()
    seed_pays_langues()
    seed_type_identification()

    print("=== Référentiels chargés ===")


if __name__ == "__main__":
    main()