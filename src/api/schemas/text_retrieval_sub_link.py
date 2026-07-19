from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class TextRetrievalSubLinksRequest(BaseModel):
    outcome_link_ids: List[int] = Field(..., min_length=1)


class TextRetrievalSubLinksResponse(BaseModel):
    id: int #sub_link_id
    outcome_links_id: int #outcome_link_id
    full_text_english: str
    url_title_english: Optional[str] = None
    outcome_sub_link_type: Optional[int] = None


class SubLinkDocument(BaseModel):
    sub_link_id: int #id
    outcome_link_id: int #outcome_links_id
    text: str
    sub_link_title: Optional[str] = None
    outcome_sub_link_type: Optional[int] = None

    def get_chunk_metadata(self) -> Dict[str, Any]:
        return {
            "source": "sub_link", 
            "sub_link_id": self.sub_link_id,
            "sub_link_title": self.sub_link_title,
            "outcome_sub_link_type": self.outcome_sub_link_type,
            "outcome_link_id": self.outcome_link_id,
        }