### SETUP AND INSTALLATION ###
- Installing django- pip install django
- starting the project: django-admin startproject mpr_backend
- creating a virtual environment: python -m venv .venv
- activating the environment: source .venv/bin/activate

## Creation/installation of apps
command: python manage.py startapp (appname):
1. # agent (AI brain and orchestration)
        - AI Agent Core: Vertex AI and Gemini integration
        - Request Logging: Track all AI calls, tokens, performance
        - Response Caching: Reduce costs & improve speed
        - Error Handling: Manage AI API failures gracefully
2. # stocks_analyser (stock market intelligence)
        - Stock Data: NSE company listings & price data(Financial times real time data.)
        - Technical Analysis: RSI, Moving Averages, Support/Resistance
        - AI Stock Analysis: Buy/sell/hold recommendations
        - Performance Tracking: Historical analysis storage
        - Financial raw data: Change of the source of data makes this the model where data is scrapped from.
3. # financial_planner (Personal financial planning)
        - Financial Goals: User investment targets & timelines
        - Investment Calculations: Inflation-adjusted projections
        - Portfolio Allocation: Asset class recommendations
        - Risk Assessment: Personalized risk profiling
4. # ar_summariser (Corporate intelligence)
        - Report Processing: Annual/interim report analysis
        - AI Summarization: Key metrics extraction
        - Investment Ratings: Company valuation assessments
        - Risk Analysis: Corporate risk factors

# Installation of dependencies
Using a requirements.txt
Contents: 
- djangorestframework
- django-cors-headers
- google-cloud-aiplatform
- google-generativeai
- requests
- python-dotenv
- google-adk
command on terminal: 
- pip install -r requirements.txt

# Registering installed apps and dependencies

"""  INSTALLED_APPS = [
    ...
    'rest_framework',
    'corsheaders'
    'agent',
    'ar_summariser',
    'stocks_analyser',
    'financial_planner',
] """

CORS_ALLOW_ALL_ORIGINS=True
CORS_ALLOW_CREDENTIALS=True

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    ...
]

# Models for the different apps
1. agent/models.py 
- Had to add a unique class to cache all the requested data to reduce AI calls.
2. financial_planner/models.py
- Contains 2 classes: FinancialGoal( contains/stores the user credentials, user sessions, goal types, risk tolerance options, goal details, calculated results and the AI recommendations), and InvestmentPlan(this is entails the investment strategy, assets allocation breakdown as well as the investment options)
3. stock_analyser
- Has 4 classes: Stock(basic fields on stocks), StockData(contains the fields of both the historical and real-time data on stocks), TechnicalIndicator(a class that defines the fields and data type for calculated technical indicators) and StockAnalysis( this is responsible for the storage/caching of AI analysed data to reduce the calls made to the AI)
4. ar_summariser
- Contains 2 classes: CompanyReport(handles the report type, report retrieval in 3 ways;upload, use of a link or retrieval of already extracted data), and the ReportSummary(handles the summarised report entailing the executive summary, key metrics(in JSON), risk analysis, AI insights as well as the technical analysis).

# Admin files for all apps
Key benefits for including the admin.py files even though we're pulling data from NSE:
- Monitoring data quality from NSE
- Debugging AI recommendations
- Managing exceptions and errors
- Empowering non-technical team members
- Ensuring system reliability
- Ermegency use
- Manual overrides and corrections
# Key feature in each model are:
- List display - columns in list view
- Search - helps in quick searches
- Filters - for easy data slicing
- Read-only fields - protects certain timestamps/data
- Fieldsets - outlines an organized form layout
- Actions - essential for bulk operations 
- Paginations - important in handling large data sets efficiently

### Migrations
making migrations: python manage.py makemigrations
migrating the created migrations: python manage.py migrate

# PUSHING TO GUTHUB
- initializing git: git init
- checking status of the repository: git status
- adding all pending files(red in colour): git add .
- making a commit: git commit -m "message for us to identify the commit"
- adding a branch name: git branch -M main(or master)
- pushing to github: git push or git push -u origin main(specifies the branch)
- for force push: git push --force -u origin main

# SERIALIZERS
- The key functions of the serializers are: data serialization, data validation and data deserialization.
IN the AGENT app, there are two basic serializers:
- AILogRequestSerializer and
- AIAnalysisRequestSerialiser
IN the AR_SUMMARISER app, the key serializers are:
- CompanyReportSerialiser
- ReportSummarySerializer
- ReportSummaryRequestSerializer
IN the FINANCIAL_PLANNER, the data is serialized by 3 serializers:
- FinancialPlanSerializer
- FinancialGoalSerializer
- InvestmentPlanSErializer
IN the STOCKS_ANALYSER, our stocks data is serialized by:
- StockSErializer
- StockDataSerializer
- TechnicalIndicatorsSerializer
- StockAnalysisSerializer
- StockAnalysisRequestSerializer
- FinancialTimesRawDataSerializer

# APPS( VIEWS, URLS AND CORE.PY FILES)
# AGENT APP
 a). <Views.py file>
 The views in this app handle 4 major functions, which are:
 - Checking the health of the agent( if the agent is functioning normallly).
 - Checking logs to and from the agent( to ai_model and back to the agent).
 - The third view handes the caching of the ai logs and requests( initially to reduce the number of times a call is made to the ai which reduces the number of tokens used).
 - A helper view function for caching the agent's logs( caches the input data, output data, request type, company, symbol, error message (if any), success(successful requests), and finally the response time).

 b). <Core.py file>
 This is the heartbeat of the whole agent,controls the functioning of all the available apps in the agent. Its responsible for the 3 main apps/tasks of the agent as well as the brain/LLM of the agent which are:
 -Initializing Vertex AI
 For all the tasks of the agent, Vertex AI through its generative models and Gemini is responsible for the hard part of the agent which is analysis, summarisations and recommendations.
 - <Stocks analysis>
 This tasks requires more clarity in data collection. The first method was to collect data directly from NSE( Nairobi Securities Exchange) but the lack of a reliable API switched me to using scrapping from the Financial Times website. In this whole task for analysing stocks, a request is built with the required data, data is scrapped from the website using beautifulsoup according to the set guardrails and fields, it it is then parsed to the agent and a result dictionary with the needed data is built for the calculation of the different fields. The calculation of <support_resistance, intelligent_levels, confidence_score, technicals, stop_loss, price_target & data_quality >. After the calculations, prompting is done to the AI for analysis, risk assessments and recommendations. The responsed is cleaned and parsed. I an error occurs, the logs are provided and the agent does a fallback to use the fallback data provided(not in real time) and gives passes the response while giving the source of the analysis.

 - <Report summarisation>
 This task is carried out according to the type of data available:
 ~Via url(the user provides a url to the agent and it downloads from the website on the url, was made impossible by the fact that most websites have restricted automatic downloads).
 ~Via Text extracted from an actual report by the user, pastes it to the agent for anaylsis
 ~The third method is through an upload by the user of an already downloaded report.
 In all of the method, data is extracted, passed to the LLM for extraction, analysis and recommendations, the response is cleaned( through a cleaning function as well as on the prompt) and parsed to the agent, content quality is then analysed. If the whole process experiences an error, an error response is passed and the reason for the error and the agent falls back to an ai_generated content content for fallback or pass an empty dictionary.

 - <Financial plan generation.>
 The agent is reponsible for the the collection of the users data and pass it to its brain for recommendations and analysis. THe brain/LLM gives recommendations according to the user's details( age, goal type, timeframe for the goal, monthly earnings and expenses and the risk tolerance(conservative, moderate or aggressive)), with this info, it recommends the monthly amount to be invested, portfolio allocations, stocks to be invested in( equities(banking/blue chip stocks/on growth/dividends/etc), mutual funds, MMF and cash money).Data is then parsed to the agent for quality check, building of a response dictionary/json. If an error occurs, the error is returned as the response.

 c). <Urls.py file>
 The urls routes for this app are just for the health check and for checking the logs from and to the AI.


 # STOCKS_ANALYSER APP
 Sole function is to analyse the requested stock from a user through the help of the agent.
 a). <Views.py file>
 Responsible for the following functions:
 ~<POST>
 *Analysing a single stock(Gets the stock's symbol, checks if it exists in the db and if it exists for less than 5 minutes, it gives the data and its timeframe, if its past 5 minutes, it gets its latest data using the agents scrapping and updates the existing one. If the stock symbol does not exist in the db, its created in the db). 
 *Bulk stocks analysis( analyses a couple of stocks once(currently restricted due to limited no. of tokens)).
 ~<GET>
 *Stock list(retrieves the available stocks in the market and falls back to the ones from the db if the agent fails to get them from the market).(for admin)
 *Stocks analysis history(retrieves the history of all analysed stocks for admin's analysis purposes and to check on any available hallucinations).
 *Get stock detail( retrieves a specific stocks's data details from the db for analysis and fact-checking)
 *Market summary(retrieves a summary of all the top gainers, losers and movers/active volume).

 b). <urls.py file>
 Contains the routes to the 8 different view functions( analyze, market-data, stocks, analysis-history, debug-history, stock/<symbol>/, bulk-analyze, market-summary).


# AR_SUMMARISER APP
The main task for the app is to summarize company's annual reports( fundamental and technical analysis)
a). <Views.py file>
Carries out 3 major tasks:
~<POST>
Summarize_report: Accepts the upload of a pdf/txt file as well as accepts the pasted text as input data for summarization and analysis and calls on the agent to summarise the uploaded file.
<GET>
company_reports: retrieves all the reports of the specified company name/symbol.
report_summary_detail: retrieves a specific report from the db using the summary_id as the pk.
latest_company_summary: responsible for going trough all the summaries of a particular company and gets the latest summary of the company.

b). <Urls.py file>
Contains the routes to view functions above.

# FINANCIAL_PLANNER
Sole purpose is planning for a financial goal(s) of the user.
a). <Views.py file>
create_cache_key: handles a cache key for the fields with decimal values for serialization and conversion by the function below.
convert_decimals_float: a helper function for recursively converting the decimals into float for serialization.
~<POST>
generate_financial_plan: calls on to the agent to generate a plan using the passed data, after a successful generation, the view creates the plan in the db using a goal_id as the pk and returns an error to the user if the generation fails.
~<GET>
get_financial_plan: this function retrieves a specific user's financial plan using the goal_id as the primary key for indexing.
user_financial_plans: retrieves the different user financial plans requested by a single user using the user's id.

# TOOLS USED
- Django Rest Framework(backend)
- Vertex AI( the brain of the whole agent)
- Beautifulsoup(for real time data scrapping from the financial times website)
- Google cloud and ai platforms( for our brain/ vertex AI through Gemini)
- PyPDF2( responsible for the retrieval/upload and summarisation of the uploaded pdfs, also for the function to download the generated response(for later))
- Django-cors-headers( connecting to our react frontend)