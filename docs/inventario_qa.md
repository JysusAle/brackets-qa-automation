# Inventario técnico relevante

Fuente: addons bajo `mxbracketsmigracion/repo_easiclinic`. No se afirma que coincidan con el despliegue QA.

## `appointment_community` — Appointment Community

- Dependencias declaradas: calendar, portal, mail, resource
- Archivos detectados: 28

## `approvals_community` — Approvals Community

- Dependencias declaradas: mail, hr
- Archivos detectados: 13

## `chattonic` — Chat-Tonic Integration

- Dependencias declaradas: mail, phone_validation, easi_patient, easi_medical_treatment
- Archivos detectados: 28

## `chattonic_appointment` — Chat-Tonic Appointment

- Dependencias declaradas: base, calendar, chattonic, easi_attention_appointment
- Archivos detectados: 14

## `dms` — Document Management System

- Dependencias declaradas: mail, http_routing, onboarding, portal, base, web
- Archivos detectados: 52

## `easi_areas_attention` — Easi manage area attention

- Dependencias declaradas: easi_medical_center
- Archivos detectados: 3

## `easi_attention_appointment` — Easi Attention Appointment

- Dependencias declaradas: easi_medical_attention, easi_medical_treatment, appointment_community, easi_areas_attention, calendar, easi_sale_attention_requests
- Archivos detectados: 47

## `easi_attention_laboratory` — Easi Attention Laboratory

- Dependencias declaradas: easi_laboratory, easi_attention_requests
- Archivos detectados: 7

## `easi_attention_requests` — Easi Attention Request

- Dependencias declaradas: easi_medical_attention, easi_medical_treatment
- Archivos detectados: 7

## `easi_clinic_history` — Easi Clinic History

- Dependencias declaradas: easi_patient
- Archivos detectados: 9

## `easi_clinic_history_attention` — Easi Clinic History Attention Bridge

- Dependencias declaradas: easi_clinic_history, easi_medical_attention
- Archivos detectados: 3

## `easi_imaging` — Easi Imaging

- Dependencias declaradas: easi_medical_attention
- Archivos detectados: 12

## `easi_laboratory` — Easi Laboratory

- Dependencias declaradas: stock, account, barcodes, easi_patient, easi_medical_personnel, easi_medical_attention
- Archivos detectados: 16

## `easi_medical_approvals` — Easi medical approvals

- Dependencias declaradas: approvals_community, easi_medical_attention
- Archivos detectados: 8

## `easi_medical_atten_request` — Easi medical attention state request

- Dependencias declaradas: easi_imaging, easi_attention_requests, easi_attention_laboratory
- Archivos detectados: 2

## `easi_medical_attention` — Easi medical attention

- Dependencias declaradas: easi_patient, easi_areas_attention, easi_medical_personnel, stock, calendar, account_edi, mail
- Archivos detectados: 23

## `easi_medical_attention_documents` — Easi Medical Attention Documents

- Dependencias declaradas: easi_medical_attention, dms
- Archivos detectados: 6

## `easi_medical_attention_portal` — Easi medical attention portal

- Dependencias declaradas: web, website, website_sale, snailmail, portal, easi_medical_attention
- Archivos detectados: 426

## `easi_medical_center` — Easi manage medical center

- Dependencias declaradas: base
- Archivos detectados: 9

## `easi_medical_personnel` — Easi Medical Personnel

- Dependencias declaradas: hr, hr_homeworking, hr_skills, hr_gamification, product, easi_medical_center
- Archivos detectados: 8

## `easi_medical_stock_location_route` — Easi Medical Stock Location Route

- Dependencias declaradas: easi_sale, stock_account
- Archivos detectados: 5

## `easi_medical_treatment` — Easi Medical Treatments

- Dependencias declaradas: easi_medical_personnel, easi_patient, easi_medical_attention
- Archivos detectados: 12

## `easi_patient` — Easi manage patient

- Dependencias declaradas: base, contacts, account, base_vat, partner_autocomplete, easi_medical_center
- Archivos detectados: 15

## `easi_pharmacy` — Easi Pharmacy

- Dependencias declaradas: stock, account, easi_sale_line_doctor
- Archivos detectados: 13

## `easi_sale` — Easi sale

- Dependencias declaradas: pos_sale, easi_medical_attention, easi_sale_line_doctor, l10n_latam_invoice_document
- Archivos detectados: 24

## `easi_sale_analytic` — Easi sale analytic

- Dependencias declaradas: easi_sale, analytic
- Archivos detectados: 5

## `easi_sale_attention_appointment` — Easi sale Attention Appointments

- Dependencias declaradas: easi_sale_attention_requests, easi_medical_stock_location_route, easi_attention_appointment
- Archivos detectados: 5

## `easi_sale_attention_requests` — Easi sale Attention Requests

- Dependencias declaradas: easi_sale, easi_attention_requests
- Archivos detectados: 9

## `easi_sale_imaging` — Easi sale Imaging

- Dependencias declaradas: easi_sale, easi_imaging
- Archivos detectados: 4

## `easi_sale_laboratory` — Easi sale Laboratory

- Dependencias declaradas: easi_sale, easi_laboratory
- Archivos detectados: 4

## `easi_sale_line_doctor` — Easi Sale Line Doctor

- Dependencias declaradas: sale_management, easi_medical_personnel
- Archivos detectados: 5

## `mxbrackets_easiclinic` — MxBrackets personalizations for Easiclinic

- Dependencias declaradas: web, hr, auth_signup, stock, contacts, hide_menu_user, hr_expense, analytic, easi_medical_center, easi_medical_attention, easi_medical_personnel, easi_sale, web_responsive, easi_sale_attention_appointment, appointment_community, kgc_og_vista, base_geolocalize, easi_medical_approvals, point_of_sale, easi_medical_treatment, dms, easi_medical_attention_documents, mail, website_partner
- Archivos detectados: 124

