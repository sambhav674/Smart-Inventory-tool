# Research -- Retail Inventory and Demand Insights

## 1. Problem statement

1.  The owner said that he does not have clear sales insights to
    identify which products sell most often and plan stock accordingly. 

2.  He experiences periods of highcustomer
    traffic, making it difficult for the owner to serve every customer
    quickly. Some customers may get tired of waiting and leave, so the shop 
    may lose potential sales and some of its regular customers.

3.  Products mentioned during the visit included Classmate books,
    Hauserpens, Red Bull and Diet Coke were amongst the best selling.

4.  The shop also handles services such as court-cover scans, record
    binding, Xerox work and smart-card generation, which add to the
    workload.

5.  This project will explore a simple Python tool for analysing genuine
    product-level sales and stock data to support inventory decisions.

## 2. Existing solutions

### Solution 1: Vyapar -- Inventory Management Software

Source: https://vyapar.com/inventory-management-software

Vyapar describes features including stock tracking, low-stock alerts,
purchase and sales management, and inventory reports.

Even though it works offline on a counter PC/phone, 
it is built around full GST invoicing and
barcode billing—creating unnecessary data-entry 
overhead for fast ₹5–₹50 walk-in stationery sale 
and lacking custom brand-profit or typo-tolerant product lookup.


### Solution 2: Zoho Inventory -- Inventory Reports

Source:
https://www.zoho.com/us/inventory/help/reports/inventory-reports.html

Zoho's documentation describes inventory reports such as Inventory
Summary, Stock Summary and Inventory Aging Summary. These reports
include information such as quantity sold, quantity purchased, stock on
hand and reorder levels.

Books/Inventory requires continuous internet, recurring monthly 
subscriptions once free limits are crossed, and complex 
multi-warehouse/double-entry accounting setup designed for 
larger distributors rather than a single neighborhood 
stationery counter.

## 3. Sources read

### Source 1: Vyapar -- Inventory Management Software

https://vyapar.com/inventory-management-software

-   I read Vyapar's description of inventory features for small
    businesses.
-   The page describes stock tracking, low-stock alerts, purchase
    management and sales insights.
-   It helped me identify common features offered by existing inventory
    tools.

### Source 2: Zoho Inventory -- Inventory Reports

https://www.zoho.com/us/inventory/help/reports/inventory-reports.html

-   I read Zoho's help documentation for its inventory reports.
-   It explains reports for stock on hand, quantities sold and
    purchased, reorder levels and ageing inventory.
-   It helped me identify useful fields to consider when designing a
    lightweight inventory-analysis tool.

## 4. Initial project direction

Based on the visit and conversation with the shop owner, the initial
direction is to:

-   organise product information by category;
-   analyse item-wise sales when reliable sales records are available;
-   highlight stock levels that approach a shopkeeper-defined reorder
    threshold; and
-   present the results in a simple, understandable report.

The exact features will be finalised after checking what real numerical
data the shop can provide. The current field notes identify products and
services, but do not yet contain 20 numerical sales or stock
observations.
