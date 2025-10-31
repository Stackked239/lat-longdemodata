# Geocodio Demographics API - Quick Start Guide

## Your API Details
- **API Key**: 3689f36e6ef999ee094f43a4490f0f3f34e3e49
- **Daily Limit**: 2,500 free lookups per day
- **Billing**: Each lookup with demographics counts as 2 lookups

## Postman Setup

### Import the Collection
1. Download `geocodio_postman_collection.json`
2. In Postman: Import → Upload Files → Select the JSON file
3. You'll see 2 pre-configured requests ready to use

### Using Variables (Recommended)
Create an environment in Postman with these variables:
```
lat = 28.5383
long = -81.5317
geocodio_api_key = 3689f36e6ef999ee094f43a4490f0f3f34e3e49
```

### Quick Test
Use the "Get Demographics - Direct" request which has your Apopka coordinates pre-loaded!

---

## API Endpoint Reference

### Base URL
```
https://api.geocod.io/v1.9/reverse
```

### Parameters

| Parameter | Required | Description | Example |
|-----------|----------|-------------|---------|
| `q` | Yes | Latitude,Longitude | `28.5383,-81.5317` |
| `fields` | Yes | Data to append | `acs-demographics` |
| `api_key` | Yes | Your API key | `3689f36e...` |

### Complete Request
```
GET https://api.geocod.io/v1.9/reverse?q=28.5383,-81.5317&fields=acs-demographics&api_key=3689f36e6ef999ee094f43a4490f0f3f34e3e49
```

---

## Response Structure

### Sample Response (Abbreviated)
```json
{
  "results": [
    {
      "formatted_address": "123 Main St, Apopka, FL 32703",
      "location": {
        "lat": 28.5383,
        "lng": -81.5317
      },
      "fields": {
        "census": {
          "tract_code": "12095000307",
          "block_group": "2"
        },
        "acs": {
          "meta": {
            "source": "American Community Survey from the US Census Bureau",
            "survey_years": "2019-2023",
            "survey_duration_years": "5"
          },
          "demographics": {
            "Median household income": {
              "Total": {
                "value": 65432,
                "margin_of_error": 5421
              }
            },
            "Population by age range": {
              "Total": {
                "value": 1543
              },
              "Age 0 to 4": {
                "value": 95
              },
              "Age 5 to 9": {
                "value": 102
              }
              // ... more age ranges
            },
            "Population by race": {
              "Total": {
                "value": 1543
              },
              "White alone": {
                "value": 1234
              }
              // ... more race categories
            }
          }
        }
      }
    }
  ]
}
```

---

## Extracting Key Data

### JavaScript (for Postman Tests)
```javascript
// Add this to your Postman "Tests" tab to parse the response
const response = pm.response.json();
const demographics = response.results[0].fields.acs.demographics;

const population = demographics['Population by age range']['Total']['value'];
const medianIncome = demographics['Median household income']['Total']['value'];

console.log('Population:', population);
console.log('Median Household Income: $', medianIncome);

// Set as environment variables for use in other requests
pm.environment.set('population', population);
pm.environment.set('median_income', medianIncome);
```

### Python
See the included `geocodio_demographics_example.py` file for a complete working example.

---

## Available Demographic Fields

The `acs-demographics` field includes:

### Income Data
- `Median household income` - **This is what you need for HHI**
- Household income by range (breakdowns)

### Population Data
- `Population by age range` - Total population and age breakdowns
- `Population by race`
- `Population by gender`

### Household Data
- Average household size
- Household types (family, non-family)

---

## Important Notes

### Geographic Level
- Data is returned at the **Census Block Group** level by default
- This is the smallest geographic area the Census Bureau provides for most demographic data
- It's NOT a true 3-mile radius, but rather the census area containing your point

### Data Accuracy
- All data from US Census Bureau American Community Survey (ACS)
- 5-year estimates (most recent: 2019-2023)
- Includes margin of error for statistical reliability

### Billing
- Each coordinate lookup = 1 lookup
- Adding demographics = +1 lookup
- **Total: 2 lookups per API call**
- Example: 1,000 addresses with demographics = 2,000 lookups = $1.00

---

## Usage Limits

### Free Tier
- 2,500 lookups/day
- Rate limited to 1,000 lookups/minute
- Perfect for testing and moderate use

### If You Need More
- **Pay-as-you-go**: $0.50 per 1,000 lookups
- **Unlimited**: $1,000/month for dedicated instance

---

## Troubleshooting

### Error: "Invalid API key"
- Check that you're using the correct key: `3689f36e6ef999ee094f43a4490f0f3f34e3e49`
- Ensure no extra spaces or characters

### Error: "No results found"
- Check coordinate format: latitude first, then longitude
- Use negative values for West longitude
- Example: Miami = `25.7617,-80.1918` (not `80.1918,-25.7617`)

### Missing demographic data
- Verify you included `fields=acs-demographics` parameter
- Check the response path: `results[0].fields.acs.demographics`

---

## Next Steps

### For True 3-Mile Radius Queries
If you need actual radius-based demographics (not just census tract):
1. Use Geocodio to get census tracts within your radius
2. Query multiple nearby points
3. Weight and aggregate the data
4. OR upgrade to Local Logic ($500/month) for native radius support

### Scaling Your Implementation
1. Test with the Postman collection
2. Implement in your application using the Python example
3. Add error handling and retry logic
4. Monitor your daily usage in the Geocodio dashboard

---

## Resources

- Geocodio Dashboard: https://dash.geocod.io
- API Documentation: https://www.geocod.io/docs/
- Support: support@geocod.io

---

**Ready to test?** Import the Postman collection and hit "Send" on the pre-configured request!
