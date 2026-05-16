from fastapi.testclient import TestClient


def test_create_department(client: TestClient) -> None:
    response = client.post(
        "/departments/",
        json={
            "name": "IT",
            "parent_id": None,
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] == 1
    assert data["name"] == "IT"
    assert data["parent_id"] is None
    assert "created_at" in data


def test_duplicate_department_name_inside_same_parent(
    client: TestClient,
) -> None:
    first_response = client.post(
        "/departments/",
        json={
            "name": "Backend",
            "parent_id": None,
        },
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/departments/",
        json={
            "name": "Backend",
            "parent_id": None,
        },
    )

    assert second_response.status_code == 409

    data = second_response.json()

    assert data["detail"] == "Department with this name already exists inside the selected parent."


def test_create_employee_in_nonexistent_department(
    client: TestClient,
) -> None:
    response = client.post(
        "/departments/999/employees/",
        json={
            "full_name": "John",
            "position": "Backend Developer",
        },
    )

    assert response.status_code == 404

    data = response.json()

    assert data["detail"] == "Department not found."


def test_create_employee(
    client: TestClient,
) -> None:
    department_response = client.post(
        "/departments/",
        json={
            "name": "IT",
            "parent_id": None,
        },
    )

    department_id = department_response.json()["id"]

    response = client.post(
        f"/departments/{department_id}/employees/",
        json={
            "full_name": "John",
            "position": "Backend Developer",
            "hired_at": "2000-01-01",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["department_id"] == department_id
    assert data["full_name"] == "John"
    assert data["position"] == "Backend Developer"


def test_get_department_tree_with_depth(
    client: TestClient,
) -> None:
    company_response = client.post(
        "/departments/",
        json={"name": "Company", "parent_id": None},
    )
    company_id = company_response.json()["id"]

    it_response = client.post(
        "/departments/",
        json={"name": "IT", "parent_id": company_id},
    )
    it_id = it_response.json()["id"]

    backend_response = client.post(
        "/departments/",
        json={"name": "Backend", "parent_id": it_id},
    )
    backend_id = backend_response.json()["id"]

    client.post(
        "/departments/",
        json={"name": "Platform", "parent_id": backend_id},
    )

    response = client.get(
        f"/departments/{company_id}?depth=2&include_employees=true"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["department"]["id"] == company_id
    assert data["department"]["name"] == "Company"

    assert len(data["children"]) == 1
    assert data["children"][0]["name"] == "IT"

    assert len(data["children"][0]["children"]) == 1
    assert data["children"][0]["children"][0]["name"] == "Backend"

    assert data["children"][0]["children"][0]["children"] == []


def test_delete_department_cascade(
    client: TestClient,
) -> None:
    parent_response = client.post(
        "/departments/",
        json={"name": "IT", "parent_id": None},
    )
    parent_id = parent_response.json()["id"]

    child_response = client.post(
        "/departments/",
        json={"name": "Backend", "parent_id": parent_id},
    )
    child_id = child_response.json()["id"]

    client.post(
        f"/departments/{child_id}/employees/",
        json={
            "full_name": "John",
            "position": "Backend Developer",
        },
    )

    delete_response = client.delete(
        f"/departments/{parent_id}?mode=cascade"
    )

    assert delete_response.status_code == 204

    parent_get_response = client.get(f"/departments/{parent_id}")
    child_get_response = client.get(f"/departments/{child_id}")

    assert parent_get_response.status_code == 404
    assert child_get_response.status_code == 404


def test_delete_department_reassign(
    client: TestClient,
) -> None:
    company_response = client.post(
        "/departments/",
        json={"name": "Company", "parent_id": None},
    )
    company_id = company_response.json()["id"]

    hr_response = client.post(
        "/departments/",
        json={"name": "HR", "parent_id": company_id},
    )
    hr_id = hr_response.json()["id"]

    it_response = client.post(
        "/departments/",
        json={"name": "IT", "parent_id": company_id},
    )
    it_id = it_response.json()["id"]

    backend_response = client.post(
        "/departments/",
        json={"name": "Backend", "parent_id": it_id},
    )
    backend_id = backend_response.json()["id"]

    client.post(
        f"/departments/{it_id}/employees/",
        json={
            "full_name": "Jhon",
            "position": "IT Manager",
        },
    )

    delete_response = client.delete(
        f"/departments/{it_id}"
        f"?mode=reassign&reassign_to_department_id={hr_id}"
    )

    assert delete_response.status_code == 204

    tree_response = client.get(
        f"/departments/{company_id}?depth=5&include_employees=true"
    )

    assert tree_response.status_code == 200

    data = tree_response.json()

    children = data["children"]

    child_names = {child["name"] for child in children}

    assert "IT" not in child_names
    assert "HR" in child_names
    assert "Backend" in child_names

    hr = next(child for child in children if child["name"] == "HR")
    backend = next(child for child in children if child["name"] == "Backend")

    assert hr["employees"][0]["full_name"] == "Jhon"
    assert hr["employees"][0]["department_id"] == hr_id

    assert backend["id"] == backend_id
    assert backend["parent_id"] == company_id


def test_cannot_move_department_inside_its_own_subtree(
    client: TestClient,
) -> None:
    company_response = client.post(
        "/departments/",
        json={"name": "Company", "parent_id": None},
    )
    company_id = company_response.json()["id"]

    it_response = client.post(
        "/departments/",
        json={"name": "IT", "parent_id": company_id},
    )
    it_id = it_response.json()["id"]

    backend_response = client.post(
        "/departments/",
        json={"name": "Backend", "parent_id": it_id},
    )
    backend_id = backend_response.json()["id"]

    response = client.patch(
        f"/departments/{it_id}",
        json={
            "parent_id": backend_id,
        },
    )

    assert response.status_code == 400

    data = response.json()

    assert data["detail"] == "Department cannot be moved inside its own subtree."


def test_cannot_make_department_its_own_parent(
    client: TestClient,
) -> None:
    department_response = client.post(
        "/departments/",
        json={"name": "IT", "parent_id": None},
    )
    department_id = department_response.json()["id"]

    response = client.patch(
        f"/departments/{department_id}",
        json={
            "parent_id": department_id,
        },
    )

    assert response.status_code == 400

    data = response.json()

    assert data["detail"] == "Department cannot be its own parent."


def test_department_name_is_trimmed(
    client: TestClient,
) -> None:
    response = client.post(
        "/departments/",
        json={"name": "   IT   ", "parent_id": None},
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "IT"


def test_get_department_tree_depth_more_than_five_returns_422(
    client: TestClient,
) -> None:
    response = client.get("/departments/1?depth=6")

    assert response.status_code == 422


def test_delete_department_reassign_requires_target_department(
    client: TestClient,
) -> None:
    department_response = client.post(
        "/departments/",
        json={"name": "IT", "parent_id": None},
    )
    department_id = department_response.json()["id"]

    response = client.delete(
        f"/departments/{department_id}?mode=reassign"
    )

    assert response.status_code == 400

    data = response.json()

    assert data["detail"] == "reassign_to_department_id is required for reassign mode."


def test_employee_text_fields_are_trimmed(
    client: TestClient,
) -> None:
    department_response = client.post(
        "/departments/",
        json={"name": "IT", "parent_id": None},
    )
    department_id = department_response.json()["id"]

    response = client.post(
        f"/departments/{department_id}/employees/",
        json={
            "full_name": "   John   ",
            "position": "   Backend Developer   ",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["full_name"] == "John"
    assert data["position"] == "Backend Developer"
