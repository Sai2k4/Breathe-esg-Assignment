# SOURCES.md

## SAP

### Format researched

I modeled SAP as a flat-file CSV export for fuel/procurement activity.

SAP data can come through:
- flat files
- OData services
- BAPI
- IDoc

For this prototype, I chose flat-file CSV.

### What I learned

SAP exports may contain:
- plant codes
- material codes
- document dates
- German column headers
- inconsistent units
- difficult lookup values

### Sample data shape

Columns:
- Belegdatum
- Werks
- Material
- Kurztext
- Menge
- ME
- Belegart
- Kostenstelle

### Why sample data looks this way

The sample uses German headers like Belegdatum, Werks, Menge, and ME to show that enterprise exports are not always clean English CSV files.

### What would break in real deployment

- unknown material codes
- missing plant lookup table
- custom SAP configurations
- multiple currencies
- multiple units
- SAP authentication complexity

## Utility Electricity

### Format researched

I modeled utility data as a portal CSV export.

Facilities teams often download electricity consumption from utility portals or energy management systems.

### What I learned

Utility data commonly includes:
- meter id
- account number
- billing start date
- billing end date
- usage
- unit
- tariff

Billing periods may not align with calendar months.

### Sample data shape

Columns:
- account_number
- meter_id
- site
- billing_start
- billing_end
- usage
- unit
- tariff

### Why sample data looks this way

The sample includes meter-level usage and billing periods because electricity data is often organized by bills rather than calendar months.

### What would break in real deployment

- PDF bills
- different utility providers
- demand charges
- time-of-use tariffs
- missing meter-site mapping

## Corporate Travel

### Format researched

I modeled travel as a CSV export from a travel platform such as Concur or Navan.

### What I learned

Business travel data may include:
- flights
- hotels
- ground transport
- airport codes
- distance
- nights
- trip id
- employee id

Different categories need different emission factors.

### Sample data shape

Columns:
- employee_id
- trip_id
- type
- start_date
- end_date
- origin
- destination
- distance_km
- nights
- amount
- currency

### Why sample data looks this way

Flights use distance. Hotels use number of nights. Ground transport uses distance.

### What would break in real deployment

- missing distance
- multi-leg flights
- airport code lookup
- cancelled bookings
- currency conversion
- different travel platform schemas