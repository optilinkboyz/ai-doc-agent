from app.models.user import User


def test_admin_can_create_and_list_departments(client):
    response = client.post("/departments", json={"name": "Platform"})
    assert response.status_code == 201
    dept_id = response.json()["id"]

    listing = client.get("/departments")
    assert listing.status_code == 200
    assert any(d["id"] == dept_id for d in listing.json())


def test_non_admin_cannot_create_department(client, db_session, current_user):
    current_user.role = "member"
    db_session.commit()

    response = client.post("/departments", json={"name": "Sales"})
    assert response.status_code == 403


def test_admin_can_assign_user_to_department(client, db_session):
    dept_resp = client.post("/departments", json={"name": "Engineering"})
    dept_id = dept_resp.json()["id"]

    other_user = User(email="member@example.com", name="Member", google_sub="sub-2")
    db_session.add(other_user)
    db_session.commit()
    db_session.refresh(other_user)

    response = client.patch(f"/users/{other_user.id}", json={"department_id": dept_id})
    assert response.status_code == 200
    assert response.json()["department_id"] == dept_id


def test_non_admin_cannot_list_users(client, current_user, db_session):
    current_user.role = "member"
    db_session.commit()

    response = client.get("/users")
    assert response.status_code == 403


def test_repository_registered_by_member_is_scoped_to_their_department(
    client, db_session, current_user
):
    dept_resp = client.post("/departments", json={"name": "Growth"})
    dept_id = dept_resp.json()["id"]

    current_user.department_id = dept_id
    current_user.role = "member"
    db_session.commit()

    create_resp = client.post("/repos", json={"full_name": "octocat/scoped-repo"})
    assert create_resp.status_code == 201
    assert create_resp.json()["department_id"] == dept_id
