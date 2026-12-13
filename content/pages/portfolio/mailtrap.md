+++
title = "Mailtrap"
path = "portfolio/mailtrap"
weight = 3
template = "portfolio-case.html"
description = "1.6M+ contacts imported and 60+ customers using campaigns in the first three months after launch."

[extra]
kind = "Commercial"
tags = ["Email infrastructure", "Data modeling", "RESTful APIs", "PostgreSQL", "OpenSearch", "React"]
layout = "screenshot"
image = "mailtrap-dashboard.png"
link = "https://mailtrap.io"
link_label = "Visit Mailtrap"
metrics = [{value = "1.6M+", label = "contacts imported"}, {value = "60+", label = "customers using campaigns"}]
period = "First three months after launch"
+++

Mailtrap started as a test inbox for developers, then added transactional email delivery. I worked on Email Campaigns, its first email marketing feature.

## From sending a message to running a campaign

Customers needed to bring their contact lists into Mailtrap, create a campaign, and send it to those contacts. We already had the infrastructure to deliver messages. Our first task was to build the campaign workflow on top of it.

## Connecting contact lists to the sending backend

I worked with our engineering squad, product manager, and designer to build the feature end to end. I designed the data model for marketing contacts, built the storage, and integrated it with the existing sending microservices.

## The first 1.6 million contacts

Within three months of launch, **60+ customers** had started using Email Campaigns, and customers had imported **1.6M+ contacts** into Mailtrap.

[![Mailtrap dashboard showing sending metrics, templates, and delivery charts](/pages/portfolio/mailtrap-dashboard.png)](/pages/portfolio/mailtrap-dashboard.png)
