# Phase 26 — Finland: Finvoice and TEAPPSXML

## Executive decision

**BLOCKED BY MISSING OFFICIAL ARTIFACTS**

Finvoice 3.0 and TEAPPSXML 3.0 are confirmed as distinct market formats. No runtime parser or validation stage is added because exact redistributable XSD/fixture/license evidence is not established.

## Official research

- Finance Finland identifies Finvoice 3.0 as the current public Finvoice schema and provides implementation guidelines, data lists and a Finvoice 3.0–TEAPPSXML 3.0 mapping.
- Tieto identifies TEAPPSXML 3.0 as a structured e-invoice format and publishes an implementation guide, description and XSD link.
- The mapping table is correspondence evidence, not proof that every Finvoice field is interchangeable with TEAPPSXML.
- Older Finvoice 1.2, 1.3, 2.0 and 2.01 remain outside this implementation scope.

## Unsupported capabilities

- Finvoice 3.0 detection, parsing and XSD validation.
- TEAPPSXML 3.0 detection, parsing and XSD validation.
- Finvoice/TEAPPSXML credit-note variants.
- Format-specific code-list/business-rule validation.
- EN 16931 conformity claims based only on mapping correspondence.
- XML format conversion or generation in another syntax.

## Artifact and fixture blocker

No official Finvoice or TEAPPSXML package was pinned with source repository/tag/commit, checksum, applicable license, redistribution permission and official fixtures.

## Test and security impact

No new parser or XML validation surface was introduced. Existing regression suites remain the applicable baseline.
