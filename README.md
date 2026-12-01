# Weather Forecast API with FastAPI

This Weather App is a simple FastAPI application that fetches weather forecast data using OpenWeatherMap, focusing on temperature and rain predictions for a specific city.

## Features

- Get the predicted average, minimum, and maximum temperature for a specific city across 1 to 5 days.
- Check whether rain is expected for a specific city across 1 to 5 days.
- Defaults to Bucharest, Romania, and a 3-day forecast.

## API Documentation

Once the server is running locally, explore the API documentation using Swagger UI at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Setup

### Requirements

- Python 3.8+
- An API key from [OpenWeatherMap](https://openweathermap.org)

### Installation

1. Clone the repository:

```bash
git clone https://your-repository-url/weather-app.git
cd weather-app
```

2. Install the required packages:

```bash
pip install -r requirements.txt
```

3. Set up your OpenWeatherMap API key. Create a `.env` file in the root directory and add your API key like this:

```env
WEATHER_API_KEY=your_api_key_here
```

## Running the Application

1. Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

The `--reload` flag enables auto-reload so the server will restart after code changes. This is useful for development, but should be removed in a production environment.

2. Access the application: Open your web browser and go to [http://127.0.0.1:8000](http://127.0.0.1:8000) to be redirected to the FastAPI automatic documentation where you can test the endpoints.

## Endpoints

- `GET /temperature`: Returns the predicted temperature in Bucharest for the next three days. The temperature can be returned in either Celsius or Fahrenheit, based on the provided query parameter.
- `GET /rain`: Indicates whether it will rain in Bucharest in the next three days with a descriptive message.

## Running Tests

To run tests, make sure you are in the project's root directory and execute:

```bash
python -m pytest -v
```

`python -m pytest` uses your active Python environment and automatically adds the current directory to `sys.path` (preventing import errors like `ModuleNotFoundError`), while `-v` displays detailed output for each test.

## Acknowledgments

- Inspired by [CesarNog/weather-app](https://github.com/CesarNog/weather-app/blob/master/README.md).

## Contributing

Contributions are welcome! Please feel free to submit a pull request.

## License

This project is open-source and available under the MIT License.