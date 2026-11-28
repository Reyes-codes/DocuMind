from pydantic import BaseModel


class PageContent(BaseModel):

    page_number: int
    text: str
    character_count: int


class ProcessedDocument(BaseModel):

    filename: str
    page_count: int
    total_characters: int
    pages_without_text: list[int]
    pages: list[PageContent]
    status: str = "processed"