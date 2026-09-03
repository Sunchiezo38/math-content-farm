from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from html import unescape
from urllib.parse import quote

from .http import ProviderError, SafeHttpClient, digest
from .schemas import SourceDocument, SourceSearchResult


class SourceProvider(ABC):
    provider_id: str
    source_type: str
    base_domain: str
    authority_role: str
    enabled_by_default = True
    credentials_required = False
    rate_limit_policy = "bounded client interval and retry-after"
    attribution_policy = "preserve provider attribution"
    snapshot_policy = "normalized metadata and short excerpt only"
    terms_notes = "public API; respect provider terms"

    def __init__(self, client=None): self.client = client or SafeHttpClient()
    @abstractmethod
    def search(self, query: str, *, limit: int = 5, language: str = "en", date_range=None) -> list[SourceSearchResult]: ...
    @abstractmethod
    def fetch(self, result: SourceSearchResult) -> SourceDocument: ...

    def _document(self, result, *, excerpt, metadata=None, license=None, authors=None, revision=None, role=None):
        excerpt = re.sub(r"\s+", " ", unescape(excerpt or "")).strip()[:1200]
        now = datetime.now(timezone.utc).isoformat()
        return SourceDocument(source_document_id=f"source.{self.provider_id}.{digest(result.locator)[:16]}", provider_id=self.provider_id, source_type=self.source_type, authority_role=role or self.authority_role, canonical_url=result.locator, title=result.title, authors=authors or [], retrieved_at=now, content_excerpt=excerpt, structured_metadata=metadata or result.structured_metadata, license=license or {"license_name":"unknown","uncertainty":True}, attribution={"required":True,"text":f"Source: {result.title} ({result.locator})"}, source_revision=revision, response_hash=digest(result.locator + excerpt), content_hash=digest(excerpt), snapshot_path="", source_quality_flags=[] if license else ["LICENSE_UNKNOWN"])


class MediaWikiProvider(SourceProvider):
    provider_id, source_type, base_domain, authority_role = "mediawiki", "WIKIMEDIA", "en.wikipedia.org", "PRIMARY_REFERENCE"
    def search(self, query, *, limit=5, language="en", date_range=None):
        domain=f"{language}.wikipedia.org"; data=self.client.get_json(f"https://{domain}/w/api.php", provider_id=self.provider_id, allowed_domains={domain}, params={"action":"query","list":"search","srsearch":query,"srlimit":min(limit,10),"format":"json"})
        return [SourceSearchResult(result_id=str(x["pageid"]),provider_id=self.provider_id,source_type=self.source_type,title=x["title"],locator=f"https://{domain}/wiki/{quote(x['title'].replace(' ','_'))}",structured_metadata={"pageid":x["pageid"]}) for x in data.get("query",{}).get("search",[])]
    def fetch(self, result):
        domain=self.base_domain; data=self.client.get_json(f"https://{domain}/w/api.php",provider_id=self.provider_id,allowed_domains={domain},params={"action":"query","pageids":result.result_id,"prop":"extracts|info|categories|revisions","exintro":1,"explaintext":1,"inprop":"url","rvprop":"ids","format":"json"})
        page=next(iter(data.get("query",{}).get("pages",{}).values())); rev=(page.get("revisions") or [{}])[0].get("revid")
        return self._document(result,excerpt=page.get("extract",""),metadata={"pageid":page.get("pageid"),"categories":[x["title"] for x in page.get("categories",[])],"canonical_url":page.get("fullurl")},revision=str(rev) if rev else None,license={"license_name":"CC BY-SA","license_url":"https://creativecommons.org/licenses/by-sa/4.0/","excerpt_storage_allowed":True})

    def fetch_formula_payload(self, result):
        """Fetch only the bounded official revision payload needed for math extraction."""
        return self.client.get_json(f"https://{self.base_domain}/w/api.php", provider_id=self.provider_id, allowed_domains={self.base_domain}, params={"action":"query","pageids":result.result_id,"prop":"revisions","rvprop":"ids|content","rvslots":"main","format":"json"})


class WikimediaPageviewsProvider(SourceProvider):
    provider_id, source_type, base_domain, authority_role = "wikimedia_pageviews", "WIKIMEDIA_PAGEVIEWS", "wikimedia.org", "POPULARITY_SIGNAL"
    def search(self, query, *, limit=5, language="en", date_range=None):
        return [SourceSearchResult(result_id=query,provider_id=self.provider_id,source_type=self.source_type,title=query,locator=f"https://{language}.wikipedia.org/wiki/{quote(query.replace(' ','_'))}")]
    def fetch(self, result):
        article=quote(result.title.replace(" ","_"))
        try:
            data=self.client.get_json(f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/all-agents/{article}/monthly/20250101/20251231",provider_id=self.provider_id,allowed_domains={self.base_domain},params={})
        except ProviderError as exc:
            if exc.code == "PROVIDER_UNAVAILABLE" and "404" in str(exc):
                return self._document(result,excerpt="",metadata={"page":result.title,"signal_name":"public_interest_signal","data_status":"no_page"},license={"license_name":"API metadata","excerpt_storage_allowed":False},role="POPULARITY_SIGNAL")
            raise
        views=sum(x.get("views",0) for x in data.get("items",[])); return self._document(result,excerpt="",metadata={"page":result.title,"date_window":"2025-01-01/2025-12-31","views":views,"signal_name":"public_interest_signal"},license={"license_name":"API metadata","excerpt_storage_allowed":False})


class StackExchangeProvider(SourceProvider):
    provider_id, source_type, base_domain, authority_role = "stackexchange_math", "STACK_EXCHANGE", "api.stackexchange.com", "AUDIENCE_SIGNAL"
    def search(self, query, *, limit=5, language="en", date_range=None):
        data=self.client.get_json(f"https://{self.base_domain}/2.3/search/advanced",provider_id=self.provider_id,allowed_domains={self.base_domain},params={"site":"math","q":query,"pagesize":min(limit,10),"order":"desc","sort":"votes","filter":"default"})
        return [SourceSearchResult(result_id=str(x["question_id"]),provider_id=self.provider_id,source_type=self.source_type,title=unescape(x["title"]),locator=x["link"],structured_metadata={"score":x.get("score",0),"answer_count":x.get("answer_count",0),"tags":x.get("tags",[])}) for x in data.get("items",[])]
    def fetch(self,result): return self._document(result,excerpt=result.title,metadata=result.structured_metadata,license={"license_name":"CC BY-SA","license_url":"https://stackoverflow.com/help/licensing","excerpt_storage_allowed":True})

    def fetch_formula_payload(self, result):
        """Use the official API's bounded body filter; callers retain attribution separately."""
        post_id = result.result_id
        return self.client.get_json(f"https://{self.base_domain}/2.3/questions/{post_id}", provider_id=self.provider_id, allowed_domains={self.base_domain}, params={"site":"math","filter":"withbody"})

    def fetch_answer_payload(self, question_id: str, *, accepted_answer_id: str | None = None):
        """Fetch at most two scored answers through the official API."""
        endpoint = f"https://{self.base_domain}/2.3/answers/{accepted_answer_id}" if accepted_answer_id else f"https://{self.base_domain}/2.3/questions/{question_id}/answers"
        params = {"site":"math", "filter":"withbody", "pagesize": 1 if accepted_answer_id else 2, "order":"desc", "sort":"votes"}
        return self.client.get_json(endpoint, provider_id=self.provider_id, allowed_domains={self.base_domain}, params=params)


class ArxivProvider(SourceProvider):
    provider_id, source_type, base_domain, authority_role = "arxiv", "ARXIV_METADATA", "export.arxiv.org", "DISCOVERY_ONLY"
    def search(self, query, *, limit=5, language="en", date_range=None):
        text=self.client.get_json(f"https://{self.base_domain}/api/query",provider_id=self.provider_id,allowed_domains={self.base_domain},allow_content_types={"application/atom+xml","application/xml","text/xml"},raw_text=True,params={"search_query":f"all:{query}","max_results":min(limit,10),"start":0})
        try: root=ET.fromstring(text)
        except ET.ParseError: return []
        ns={"a":"http://www.w3.org/2005/Atom"}; out=[]
        for entry in root.findall("a:entry",ns):
            get=lambda tag: (entry.findtext(f"a:{tag}",default="",namespaces=ns) or "").strip()
            authors=[(x.findtext("a:name",default="",namespaces=ns) or "").strip() for x in entry.findall("a:author",ns)]
            identifier=get("id"); out.append(SourceSearchResult(result_id=identifier,provider_id=self.provider_id,source_type=self.source_type,title=get("title"),locator=identifier,structured_metadata={"summary":get("summary"),"authors":authors,"published_at":get("published"),"updated_at":get("updated")}))
        return out
    def fetch(self,result): return self._document(result,excerpt=result.structured_metadata.get("summary","")[:1000],metadata=result.structured_metadata,authors=result.structured_metadata.get("authors"),license={"license_name":"metadata/API terms","excerpt_storage_allowed":True})


class CrossrefProvider(SourceProvider):
    provider_id, source_type, base_domain, authority_role = "crossref", "CROSSREF_METADATA", "api.crossref.org", "SECONDARY_REFERENCE"
    def search(self, query, *, limit=5, language="en", date_range=None):
        data=self.client.get_json(f"https://{self.base_domain}/works",provider_id=self.provider_id,allowed_domains={self.base_domain},params={"query":query,"rows":min(limit,10),"select":"DOI,title,author,URL,published,abstract"})
        out=[]
        for x in data.get("message",{}).get("items",[]):
            title=(x.get("title") or [""])[0]; out.append(SourceSearchResult(result_id=x.get("DOI",""),provider_id=self.provider_id,source_type=self.source_type,title=title,locator=x.get("URL") or f"https://doi.org/{x.get('DOI','')}",structured_metadata={"authors":[a.get("family","") for a in x.get("author",[])],"abstract":re.sub("<[^>]+>"," ",x.get("abstract","") or "")[:1000]}))
        return out
    def fetch(self,result): return self._document(result,excerpt=result.structured_metadata.get("abstract","")[:1000],metadata=result.structured_metadata,authors=result.structured_metadata.get("authors"),license={"license_name":"metadata/API terms","excerpt_storage_allowed":True})


DEFAULT_PROVIDERS = [MediaWikiProvider, WikimediaPageviewsProvider, StackExchangeProvider, ArxivProvider, CrossrefProvider]
