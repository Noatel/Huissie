"""Praat met de openbare API achter woonnetrijnmond.nl (Embrace Cloud).

Het aanbod komt van een GraphQL-API die ook zonder inloggen werkt.
"""
import requests

GRAPHQL_URL = "https://housing.mesh-router.embracecloud.nl/graphql"
TENANT = "woonnetrijnmond"
SITE = "https://www.woonnetrijnmond.nl"

USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) Huissie/1.0 (persoonlijke woningmelder)"

PUBLICATIONS_QUERY = """
query huissiePublications($first: Int, $after: String, $locale: String, $filter: HousingWherePublicationFilterInput) {
  housingPublications(orderBy: STARTDATE_ASC, locale: $locale, filter: $filter) {
    nodes(first: $first, after: $after) {
      pageInfo { hasNextPage endCursor }
      edges {
        node {
          id
          startTime
          allocationProcess { name }
          unit {
            slug { value }
            basicRent { exact }
            grossRent { exact }
            location { addressLine1 addressLine2 addressLine3 }
            numberOfBedrooms { exact }
            availableFor { name }
            suitability
            unitUsageType
            photos(size: PRESENTATION) { edges { node { url } } }
          }
        }
      }
    }
  }
}
"""

# Voorwaarden (inkomen, huishouden) per woning. De regels zijn een boom van and/or met tekst in de bladeren.
_RULE = "name and { %s } or { %s }"
_LEAF = "name"
_TREE = _LEAF
for _ in range(4):
    _TREE = _RULE % (_TREE, _TREE)

MATCH_RULES_QUERY = """
query huissieRules($publicationId: ID!, $locale: String) {
  housingPublicationMatchRules(input: {publicationId: $publicationId}, locale: $locale) {
    publication { requirementMatchRules { %s } priorityMatchRules { %s } }
  }
}
""" % (_TREE, _TREE)

# Zelfde filter als de site zelf gebruikt: losse woningen en clusters, geen seniorencomplexen
DEFAULT_FILTER = {
    "or": [
        {"unitUsageType": {"eq": "STANDARD"}},
        {"unitUsageType": {"eq": "CLUSTER"}},
    ]
}


class WoonnetClient:
    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.headers["User-Agent"] = USER_AGENT

    # ---------- aanbod ----------

    def _post(self, query: str, variables: dict) -> dict:
        r = self.session.post(
            GRAPHQL_URL,
            headers={"content-type": "application/json", "x-ec-tenant-id": TENANT},
            json={"query": query, "variables": variables},
            timeout=60,
        )
        r.raise_for_status()
        data = r.json()
        if data.get("errors"):
            raise RuntimeError(f"GraphQL-fout: {data['errors'][0].get('message')}")
        return data["data"]

    def match_rules(self, publication_id: str) -> tuple[dict | None, dict | None]:
        """Geeft (voorwaarden, voorrangsregels) van een woning."""
        data = self._post(MATCH_RULES_QUERY, {"publicationId": publication_id, "locale": "nl-NL"})
        pub = data["housingPublicationMatchRules"]["publication"]
        return pub["requirementMatchRules"], pub["priorityMatchRules"]

    def publications(self) -> list[dict]:

        result: list[dict] = []
        after = None
        for _ in range(50):  # veiligheidsgrens
            data = self._post(
                PUBLICATIONS_QUERY,
                {"first": 100, "after": after, "locale": "nl-NL", "filter": DEFAULT_FILTER},
            )
            nodes = data["housingPublications"]["nodes"]
            result.extend(e["node"] for e in nodes["edges"])
            if not nodes["pageInfo"]["hasNextPage"]:
                break
            after = nodes["pageInfo"]["endCursor"]
        return result
