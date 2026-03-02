# Project CRM Schema

This extension adds stakeholder/CRM tables around the existing `project` and `project_file` model.

## New tables

- `sgk_crm_address`
- `sgk_crm_organization`
- `sgk_crm_person`
- `sgk_crm_project_role`
- `sgk_ref_ch_postal`

## Role mapping (`sgk_crm_project_role`)

Supported `role_code` values used by the UI:

- `CLIENT` (Bauherr)
- `OWNER` (Eigentuemer)
- `ARCHITECT`
- `CONTRACTOR` (Baumeister)

Each role row points to organization/person/address records.

## Project table extension

The UI expects additional optional columns in `project`:

- `postal_code`
- `city`
- `canton`
- `country_code`
- `building_no`
- `parcel_no`

The code auto-creates missing columns at runtime via `project_crm.ensure_crm_schema(...)`.

## Postal reference import

Use:

```powershell
python scripts/import_ch_postal_ref.py
```

This downloads `CH.zip` from GeoNames and upserts records into `sgk_ref_ch_postal`.

## Runtime integration

- New project dialog:
  - role fields (`Bauherr`, `Eigentuemer`, `Architekt`, `Baumeister`) are CRM dropdowns
  - \"Neu erfassen\" creates organization + address + optional responsible person
  - project address can be selected from address master (`Adress-Stamm`) or created as new address
  - writes project core fields
  - writes role assignments by organization id
  - uses PLZ/Ort completer from `sgk_ref_ch_postal`
- Project manager edit:
  - loads full project + role fields
  - updates project + role assignments
- Project manager window:
  - new `CRM` button opens `crm_master_dialog` (firms, people, addresses CRUD)
