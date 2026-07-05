from tests.factories.catalog import make_tag


async def test_list_tags(client, db_session):
    await make_tag(db_session, name="Gift wrapped")
    await make_tag(db_session, name="Free delivery")

    response = await client.get("/api/v1/tags")
    assert response.status_code == 200
    names = {t["name"] for t in response.json()}
    assert names == {"Gift wrapped", "Free delivery"}
