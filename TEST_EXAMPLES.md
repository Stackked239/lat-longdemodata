# Quick Test Examples

## Test in Browser (Copy & Paste)
Just paste this URL in your browser to see the raw JSON response:

```
https://api.geocod.io/v1.9/reverse?q=28.5383,-81.5317&fields=acs-demographics&api_key=3689f36e6ef999ee094f43a4490f0f3f34e3e49
```

---

## Test with cURL (Command Line)

### Basic Test - Your Area (Apopka, FL)
```bash
curl "https://api.geocod.io/v1.9/reverse?q=28.5383,-81.5317&fields=acs-demographics&api_key=3689f36e6ef999ee094f43a4490f0f3f34e3e49"
```

### Pretty Print the JSON
```bash
curl "https://api.geocod.io/v1.9/reverse?q=28.5383,-81.5317&fields=acs-demographics&api_key=3689f36e6ef999ee094f43a4490f0f3f34e3e49" | jq
```

### Extract Just Population and Income
```bash
curl -s "https://api.geocod.io/v1.9/reverse?q=28.5383,-81.5317&fields=acs-demographics&api_key=3689f36e6ef999ee094f43a4490f0f3f34e3e49" | jq '.results[0].fields.acs.demographics | {"population": .["Population by age range"]["Total"]["value"], "median_income": .["Median household income"]["Total"]["value"]}'
```

---

## More Test Locations

### Orlando, FL
```
Lat/Long: 28.5383, -81.3792
URL: https://api.geocod.io/v1.9/reverse?q=28.5383,-81.3792&fields=acs-demographics&api_key=3689f36e6ef999ee094f43a4490f0f3f34e3e49
```

### Miami, FL
```
Lat/Long: 25.7617, -80.1918
URL: https://api.geocod.io/v1.9/reverse?q=25.7617,-80.1918&fields=acs-demographics&api_key=3689f36e6ef999ee094f43a4490f0f3f34e3e49
```

### New York City
```
Lat/Long: 40.7128, -74.0060
URL: https://api.geocod.io/v1.9/reverse?q=40.7128,-74.0060&fields=acs-demographics&api_key=3689f36e6ef999ee094f43a4490f0f3f34e3e49
```

### Los Angeles, CA
```
Lat/Long: 34.0522, -118.2437
URL: https://api.geocod.io/v1.9/reverse?q=34.0522,-118.2437&fields=acs-demographics&api_key=3689f36e6ef999ee094f43a4490f0f3f34e3e49
```

---

## JavaScript Fetch Example

```javascript
async function getDemographics(lat, lon) {
    const apiKey = '3689f36e6ef999ee094f43a4490f0f3f34e3e49';
    const url = `https://api.geocod.io/v1.9/reverse?q=${lat},${lon}&fields=acs-demographics&api_key=${apiKey}`;
    
    try {
        const response = await fetch(url);
        const data = await response.json();
        
        const demographics = data.results[0].fields.acs.demographics;
        
        return {
            location: data.results[0].formatted_address,
            population: demographics['Population by age range']['Total']['value'],
            medianIncome: demographics['Median household income']['Total']['value']
        };
    } catch (error) {
        console.error('Error:', error);
        return null;
    }
}

// Usage
getDemographics(28.5383, -81.5317).then(data => {
    console.log(`Location: ${data.location}`);
    console.log(`Population: ${data.population.toLocaleString()}`);
    console.log(`Median Income: $${data.medianIncome.toLocaleString()}`);
});
```

---

## Google Sheets Integration

You can use this in Google Sheets with Apps Script:

```javascript
function getDemographics(lat, lon) {
  const apiKey = '3689f36e6ef999ee094f43a4490f0f3f34e3e49';
  const url = `https://api.geocod.io/v1.9/reverse?q=${lat},${lon}&fields=acs-demographics&api_key=${apiKey}`;
  
  const response = UrlFetchApp.fetch(url);
  const data = JSON.parse(response.getContentText());
  
  if (data.results && data.results.length > 0) {
    const demographics = data.results[0].fields.acs.demographics;
    return [
      demographics['Population by age range']['Total']['value'],
      demographics['Median household income']['Total']['value']
    ];
  }
  
  return ['Error', 'Error'];
}

// In a cell, use:
// =getDemographics(A2, B2)
// Where A2 = latitude, B2 = longitude
```

---

## Make.com (Integromat) HTTP Module

**Module**: HTTP > Make a Request

**Settings**:
- URL: `https://api.geocod.io/v1.9/reverse`
- Method: `GET`
- Query String:
  - `q`: `{{latitude}},{{longitude}}`
  - `fields`: `acs-demographics`
  - `api_key`: `3689f36e6ef999ee094f43a4490f0f3f34e3e49`

**Parse Response**:
- Population: `{{results[].fields.acs.demographics.Population by age range.Total.value}}`
- Income: `{{results[].fields.acs.demographics.Median household income.Total.value}}`

---

## Usage Tracking

Check your usage at: https://dash.geocod.io/

Your daily reset is at **midnight UTC** (7 PM EST / 4 PM PST).

---

## Cost Calculator

Quick math:
- 100 lookups with demographics = 200 lookups = **FREE** (under daily limit)
- 1,000 lookups with demographics = 2,000 lookups = **$1.00**
- 10,000 lookups with demographics = 20,000 lookups = **$10.00**
- 100,000 lookups with demographics = 200,000 lookups = **$100.00**

Remember: First 2,500 lookups per day are FREE!
