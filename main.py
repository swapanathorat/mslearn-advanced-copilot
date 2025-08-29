import json
from os.path import dirname, abspath, join
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles


current_dir = dirname(abspath(__file__))
wellknown_path = join(current_dir, ".well-known")
historical_data = join(current_dir, "weather.json")

app = FastAPI()
app.mount("/.well-known", StaticFiles(directory=wellknown_path), name="static")


# load historical json data and serialize it:
with open(historical_data, "r") as f:
    data = json.load(f)

@app.get('/')
def root():
    """
    Allows to open the API documentation in the browser directly instead of
    requiring to open the /docs path.
    """
    return RedirectResponse(url='/docs', status_code=301)


@app.get('/countries')
def countries():
    return list(data.keys())


@app.get('/countries/{country}/{city}/{month}')
def monthly_average(country: str, city: str, month: str):
    return data[country][city][month]

@app.get('/countries/{country}/cities')
def get_cities(country: str) -> list[str]:
    """
    Retrieve the list of cities for a given country/region.

    Parameters:
    country (str): The name of the country/region.

    Returns:
    list[str]: A list of city names available for the specified country.

    Edge Cases:
    - If the country does not exist, returns an empty list.
    - Handles case sensitivity by matching the exact key.

    Raises:
    - None. Returns an empty list for missing countries to avoid exceptions.
    """
    # Check if the country exists in the data
    if country in data:
        return list(data[country].keys())
    # Country not found, return empty list
    return []


# Generate the OpenAPI schema:
openapi_schema = app.openapi()
with open(join(wellknown_path, "openapi.json"), "w") as f:
    json.dump(openapi_schema, f)

