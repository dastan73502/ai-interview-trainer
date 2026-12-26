"""Interview questions by role, stage and difficulty.

Demo mode asks these as they are. With an API key, Alex gets a few of them as ideas and adapts them.
"""

from typing import NamedTuple


class RoleQuestions(NamedTuple):
    basic_fundamentals: list[str]
    hard_fundamentals: list[str]
    basic_deep_dive: list[str]
    hard_deep_dive: list[str]
    cases: list[str]  # these finish the sentence "How would you approach ...?"


ROLE_QUESTIONS: dict[str, RoleQuestions] = {
    "ml_engineer": RoleQuestions(
        [
            "How do you tell whether a model is overfitting, and what do you do about it?",
            "Why do we split data into training, validation and test sets?",
            "What is the difference between precision and recall? Give a case where each matters more.",
            "What does gradient descent do, and what happens when the learning rate is too high?",
            "How would you turn a text or category column into something a model can use?",
            "What is the difference between classification and regression? Give an example of each.",
        ],
        [
            "Fraud is 0.3% of transactions. How would you evaluate a fraud detection model?",
            "What is the difference between L1 and L2 regularization in practice?",
            "How does data leakage happen, and how do you catch it before release?",
            "When is a well calibrated probability more useful than a better ranking?",
            "How do you choose between gradient boosting and a neural network for tabular data?",
            "Why can cross-validation give you a wrong picture on time series data?",
        ],
        [
            "Your training loss does not go down at all. What do you check first?",
            "Tell me how you would fine-tune a pretrained image model on 500 photos.",
            "What do dropout and early stopping do, and when would you use them?",
            "Your model is 95% accurate and your colleague is not impressed. Why might they be right?",
            "How would you put a trained model behind an API so that others can use it?",
            "How do you compare two models fairly?",
        ],
        [
            "Explain self-attention step by step, as if I had never seen a transformer.",
            "Your validation score is great but production results are poor. How do you investigate?",
            "When would you choose retrieval-augmented generation over fine-tuning?",
            "How do you detect data drift, and what do you do once you have found it?",
            "You need to cut inference latency by half without losing much quality. What are your options?",
            "How would you evaluate a language model feature that has no single right answer?",
        ],
        [
            "a service that recommends products to a million users in real time",
            "a system that flags harmful comments within a second of posting",
            "a document search assistant for a law firm",
            "a pipeline that retrains and releases a demand forecast every week",
        ],
    ),
    "data_scientist": RoleQuestions(
        [
            "What does a p-value tell you, and what does it not tell you?",
            "How do you handle missing data, and what can go wrong?",
            "When is the median a better summary than the mean?",
            "What is the difference between correlation and causation? Give an example that fooled someone.",
            "What do you look at first when you open a new dataset?",
            "How does linear regression work, and what does it assume?",
        ],
        [
            "How would you explain a confidence interval to a manager?",
            "How do you decide how many users an experiment needs?",
            "What happens to your conclusions when you test twenty hypotheses at once?",
            "What is Simpson's paradox, and how would you notice it in your data?",
            "When would you prefer a Bayesian approach to a classical test?",
            "How do you deal with strong outliers that turn out to be real customers?",
        ],
        [
            "How would you build a first model that predicts which customers will leave?",
            "Your model has one feature that is far more important than the rest. What do you suspect?",
            "How would you design a simple A/B test for a new button?",
            "How do you decide which features to keep?",
            "You have found something interesting in the data. How do you check that it is not luck?",
            "How would you present a model to people who do not know statistics?",
        ],
        [
            "An A/B test shows a lift that disappears after two weeks. What could explain it?",
            "How do you choose between a simple interpretable model and a more accurate black box?",
            "How would you estimate the effect of a feature when you cannot run an experiment?",
            "Users in an experiment influence each other. How does that change your design?",
            "Your test shows no effect. How do you tell a true zero from a weak test?",
            "Sales want one number for customer lifetime value. How do you build it, and what do you warn them about?",
        ],
        [
            "a churn prediction system for a subscription business",
            "an experimentation platform for a company with fifty product teams",
            "a dynamic pricing model for a taxi service",
            "a system that finds fake reviews on a marketplace",
        ],
    ),
    "data_analyst": RoleQuestions(
        [
            "Explain the difference between INNER JOIN and LEFT JOIN, with an example where it matters.",
            "How would you find duplicate records in a large table, and decide which one to keep?",
            "What is the difference between WHERE and HAVING?",
            "Which chart would you use to compare sales across ten shops, and why?",
            "How does NULL behave in comparisons and in COUNT?",
            "What do you check before you trust a new data source?",
        ],
        [
            "Which chart would you use to show retention, and why?",
            "When would you use a window function instead of GROUP BY?",
            "How would you calculate a rolling seven-day average in SQL?",
            "How do you define an active user, and why is that harder than it sounds?",
            "A query takes twenty minutes. How do you make it faster?",
            "How can an average hide what is really happening? Give an example.",
        ],
        [
            "Two dashboards show different revenue for the same day. What do you do?",
            "How would you find the top three products in each category with SQL?",
            "A manager asks for 'all the data'. How do you respond?",
            "How would you clean a customer list with misspelled cities and mixed date formats?",
            "How do you make a dashboard that people actually open?",
            "You sent a report and then found an error in it. What do you do?",
        ],
        [
            "Daily active users dropped 15% yesterday. Walk me through your investigation.",
            "Conversion went up but total orders went down. How can both be true?",
            "How would you build a cohort analysis, and what would you look for in it?",
            "An executive wants numbers that support a decision they have already made. What do you do?",
            "How would you set up alerts for data quality without annoying everyone?",
            "How would you measure whether a loyalty program is worth its cost?",
        ],
        [
            "a reporting layer that a whole company uses for weekly decisions",
            "a dashboard for a food delivery company's operations team",
            "a tracking plan for a new mobile app",
            "a self-service analytics setup for people who do not know SQL",
        ],
    ),
    "backend_developer": RoleQuestions(
        [
            "What is a database transaction, and when do you need one?",
            "How does a database index speed up reads, and what does it cost?",
            "What is the difference between GET, POST, PUT and DELETE?",
            "When do you return a 400, a 401, a 404 and a 500?",
            "How should an application store user passwords?",
            "What is the difference between a process and a thread?",
        ],
        [
            "What makes an HTTP endpoint idempotent, and why does it matter?",
            "Which problems do database isolation levels solve? Pick two levels and compare them.",
            "How do you change a table with a hundred million rows without downtime?",
            "When would you choose a document database over a relational one?",
            "How does a connection pool work, and what happens when it runs out?",
            "How would you version a public API that many clients depend on?",
        ],
        [
            "An endpoint became slow under load. How do you find the cause?",
            "What is the N+1 query problem, and how do you fix it?",
            "How would you add pagination to an endpoint that returns thousands of records?",
            "What would you test in an endpoint that creates an order?",
            "Where would you add a cache in a simple web application, and what could go wrong?",
            "A user reports an error that you cannot reproduce. What do you do?",
        ],
        [
            "How would you prevent two users from buying the last item in stock?",
            "When would you add a message queue, and what new problems does it bring?",
            "A payment provider times out. You do not know if the customer was charged. What now?",
            "Memory use of your service grows until it crashes every two days. How do you investigate?",
            "How would you split a large service in two without stopping the business?",
            "How do you protect a service when one of its dependencies becomes slow?",
        ],
        [
            "a URL shortener that handles 10,000 requests per second",
            "a booking system for a cinema chain",
            "a notification service that sends email, SMS and push messages",
            "a file storage service with sharing and access rights",
        ],
    ),
    "frontend_developer": RoleQuestions(
        [
            "Explain closures in JavaScript with an example you have used.",
            "What is the difference between let, const and var?",
            "How do you center an element on a page, and which ways do you know?",
            "What does async/await do, and how do you handle errors with it?",
            "Why should you use a button element instead of a clickable div?",
            "What is the difference between props and state in React?",
        ],
        [
            "What happens in the browser between typing a URL and seeing the page?",
            "When does a React component re-render, and how do you control it?",
            "How does the event loop order promises, timers and rendering?",
            "What is cross-site scripting, and how does a frontend defend against it?",
            "What causes layout shift, and how do you prevent it?",
            "What are the trade-offs between rendering on the server and in the browser?",
        ],
        [
            "How would you build a search box that asks the server while the user types?",
            "A form has ten fields. How do you handle validation and error messages?",
            "Your layout breaks on a small phone. How do you find and fix the problem?",
            "How do you show loading, empty and error states in a list?",
            "What would you test in a login form component?",
            "When does a useEffect cause bugs? Tell me about one you met or can imagine.",
        ],
        [
            "A page feels slow on a mid-range phone. How do you diagnose it?",
            "How do you decide where state should live in a large application?",
            "How would you make a custom dropdown accessible?",
            "How would you render a table with a hundred thousand rows?",
            "Your bundle has grown to four megabytes. What do you do?",
            "How would you move an old application to a new framework step by step?",
        ],
        [
            "a collaborative document editor in the browser",
            "a component library used by six teams",
            "a news feed with infinite scrolling, images and video",
            "a checkout page that must work on a slow connection",
        ],
    ),
    "qa_game_tester": RoleQuestions(
        [
            "What does a good bug report contain, and why each part?",
            "How would you test a login screen if you had only 15 minutes?",
            "What is the difference between a bug and a design problem in a game?",
            "What is regression testing, and when do you do it?",
            "Which edge cases would you try in a character name field?",
            "What do you check first when you get a new build of a game?",
        ],
        [
            "What is the difference between severity and priority? Give an example where they differ.",
            "How do equivalence classes and boundary values reduce the number of tests? Show me on a health bar.",
            "Which tests in a game would you automate, and which would you never automate?",
            "How do you decide that testing is finished?",
            "How would you plan testing for a game that ships on three consoles and PC?",
            "What makes a test case hard to maintain?",
        ],
        [
            "A crash happens about once in fifty sessions. How do you reproduce it?",
            "How would you test a jump in a platform game?",
            "How would you test an in-game shop that takes real money?",
            "The game drops to 20 frames per second in one area. What do you put in the report?",
            "How would you test that a saved game always loads correctly?",
            "You found forty bugs in one day. How do you decide which to report first?",
        ],
        [
            "A developer closes your bug as 'works as designed' and you disagree. What do you do?",
            "How do you give useful feedback on whether a game level is fun?",
            "How would you test matchmaking when you do not have thousands of players?",
            "Two days before release you find a serious bug that is rare. What do you recommend, and why?",
            "Playtesters say a boss is unfair, but the numbers look fine. How do you investigate?",
            "How would you look for exploits in a multiplayer economy?",
        ],
        [
            "a test plan for an online multiplayer game before launch",
            "a playtest program for a puzzle game aimed at children",
            "a test strategy for a big seasonal update of a live game",
            "a process for testing a game translated into twelve languages",
        ],
    ),
    "devops_engineer": RoleQuestions(
        [
            "What is the difference between a container and a virtual machine?",
            "What should a good CI pipeline check before a merge?",
            "What happens when you type a domain name and DNS resolves it?",
            "What is the difference between a container image and a running container?",
            "Which Linux commands do you use first when a server feels slow?",
            "Why do teams describe infrastructure as code?",
        ],
        [
            "How do you manage secrets for an application?",
            "What is the difference between a liveness and a readiness check?",
            "How do you keep container images small and safe?",
            "How do you handle the state file when several people use Terraform?",
            "What is the difference between a service level objective and an agreement?",
            "How does traffic from the internet reach a container in Kubernetes?",
        ],
        [
            "A container keeps restarting. How do you find out why?",
            "The CI pipeline takes forty minutes. How do you make it faster?",
            "A disk on a production server is full. What do you do now, and what do you do later?",
            "How would you set up automatic deployment for a small web application?",
            "How do you roll back a bad release?",
            "The tests pass on a laptop but fail in CI. What could be different?",
        ],
        [
            "A deployment caused errors for some users. Walk me through your response.",
            "Compare blue-green and canary deployments. When would you use each?",
            "Which signals would you alert on for a web service, and which would you not?",
            "The cloud bill doubled in a month. How do you find out why?",
            "How would you test that your backups and recovery plan really work?",
            "How do you ship a database change together with new application code safely?",
        ],
        [
            "a deployment platform for twenty small services",
            "a monitoring setup for an online shop before its biggest sale",
            "a disaster recovery plan for a payment company",
            "test environments that appear for every pull request and then disappear",
        ],
    ),
    "product_manager": RoleQuestions(
        [
            "Pick a product you use every day. What would you improve first, and why?",
            "How do you learn whether a problem is real before building anything?",
            "What makes a good user story?",
            "How would you interview a user without leading them to the answer you want?",
            "What belongs in a first version, and what does not?",
            "How do you know that a feature was a success?",
        ],
        [
            "How do you choose the main metric for a new feature?",
            "How do you decide what not to build?",
            "How do you size a market when you have almost no data?",
            "When should a team stop improving a product and rethink it?",
            "How do you set a price for something new?",
            "Which metric looks good but often misleads product teams?",
        ],
        [
            "Users keep asking for a feature that you think is a bad idea. What do you do?",
            "Many people sign up and never come back. How do you find out why?",
            "You have five requests and time for two. How do you choose?",
            "How would you improve the first five minutes of a mobile app?",
            "A feature you launched is used by 2% of users. What now?",
            "How would you explain a delay to a customer who is waiting?",
        ],
        [
            "Engineering says your top feature takes three months. What do you do?",
            "A feature raised engagement but lowered revenue. How do you decide its future?",
            "A competitor launches exactly what you planned. How do you react?",
            "Your largest customer wants something that hurts everyone else. What do you do?",
            "How would you retire a feature that a small group of users loves?",
            "Two leaders want opposite things from your roadmap. How do you handle it?",
        ],
        [
            "a study app for university students, from idea to first release",
            "a feature that helps people split bills with friends",
            "a marketplace that connects language tutors and learners",
            "a version of a popular taxi app for older people",
        ],
    ),
    "sales_manager": RoleQuestions(
        [
            "How do you prepare for a first call with a new customer?",
            "What is the difference between a feature and a benefit? Show me with a product you know.",
            "Which questions help you find out what a customer really needs?",
            "What do you write down after a sales call, and why?",
            "How do you decide whether a lead is worth your time?",
            "What would you say in the first twenty seconds of a cold call?",
        ],
        [
            "How do you forecast your sales for the next quarter, and how do you know the forecast is honest?",
            "How do you sell to a company where five people have to agree?",
            "When is giving a discount a mistake?",
            "Which numbers in a sales funnel do you check every week, and what do they tell you?",
            "How do you protect the price when a competitor is 20% cheaper?",
            "How do you decide which customers to keep and which to let go?",
        ],
        [
            "A customer says 'it is too expensive'. What do you answer?",
            "A customer was interested and has not replied for two weeks. What do you do?",
            "Sell me something that is on your desk right now.",
            "You are behind your target with one week left in the month. What do you do?",
            "A customer asks a question you cannot answer. What do you say?",
            "You notice that the product does not fit what the customer needs. What do you do?",
        ],
        [
            "Your biggest customer threatens to leave a month before renewal. Walk me through your plan.",
            "Your team hits its call target but sales go down. How do you investigate?",
            "A colleague promised a customer something the company cannot deliver. How do you handle it?",
            "How would you enter a new region where nobody knows your brand?",
            "Tell me how you would negotiate with a buyer who only talks about price.",
            "How would you turn an average salesperson on your team into a strong one?",
        ],
        [
            "a plan to win the first ten customers for a new office coffee service",
            "a sales process for a company that has only sold through friends so far",
            "a loyalty offer that keeps small business customers for longer than a year",
            "a two-week training for new salespeople",
        ],
    ),
    "marketing_specialist": RoleQuestions(
        [
            "How would you describe the target audience of a brand you like?",
            "What is the difference between reach, clicks and conversions?",
            "What makes a good headline? Improve one that you have seen recently.",
            "How do you choose a channel for a small advertising budget?",
            "What belongs in a brief for a designer?",
            "Why do companies test two versions of an ad?",
        ],
        [
            "How do you tell which channel really brought the customer?",
            "How do customer acquisition cost and lifetime value work together?",
            "When should a company invest in its brand instead of direct sales ads?",
            "How do you find a position for a product in a crowded market?",
            "How would you split a yearly marketing budget, and what would make you change it?",
            "What can go wrong when a team looks only at the cost of a click?",
        ],
        [
            "An ad gets many clicks and no sales. What do you check?",
            "How would you plan one month of social media posts for a local bakery?",
            "Someone leaves an angry comment under your post. How do you react?",
            "Fewer people open your newsletter every month. What do you try?",
            "Pick an advert you remember. Why did it work on you?",
            "How would you promote an event with almost no budget?",
        ],
        [
            "A campaign went viral for the wrong reason. What do you do in the first two hours?",
            "The sales team says your leads are bad. How do you find out who is right?",
            "How would you launch a product in a country you do not know?",
            "Your cost per customer doubled in three months. How do you investigate?",
            "How would you measure whether a billboard campaign worked?",
            "The director wants a slogan that you think will hurt the brand. How do you respond?",
        ],
        [
            "a launch campaign for a new sports drink",
            "a plan to bring former customers back to an online clothing shop",
            "a marketing plan for a small language school with a tight budget",
            "a rebranding of a family restaurant that wants younger guests",
        ],
    ),
    "customer_support": RoleQuestions(
        [
            "What does good customer support look like to you? Give an example you experienced.",
            "How do you explain something technical to a customer who is not technical?",
            "What do you find out first when a customer says 'it does not work'?",
            "How is support in a chat different from support on the phone?",
            "How do you say no to a customer without sounding cold?",
            "What do you write in a ticket so that a colleague can take it over?",
        ],
        [
            "Which numbers show that a support team works well, and which ones mislead?",
            "How do you decide which tickets come first when everything looks urgent?",
            "How do you decide what belongs in a help article?",
            "When should support break a company rule for a customer?",
            "How do you keep quality high while replies get faster?",
            "How do you turn repeated complaints into a change in the product?",
        ],
        [
            "A customer shouts at you about a mistake that was not yours. What do you say?",
            "You promised a reply today and still have no answer. What do you do?",
            "A customer asks for a refund two days after the deadline. How do you handle it?",
            "Two chats and a phone call arrive at the same moment. What do you do?",
            "You gave a customer wrong information. What now?",
            "Write me the first two sentences of a reply to a customer whose order was lost.",
        ],
        [
            "A service is down and four hundred tickets arrive in an hour. What do you do?",
            "A customer threatens to post a bad review unless they get money. How do you react?",
            "A strong team member has become short with customers. How do you deal with it?",
            "Satisfaction fell from 92% to 81% in a month. How do you find the cause?",
            "Someone who claims to be a customer asks for data from an account. What do you do?",
            "Management wants to replace half of the team's replies with a chatbot. What do you advise?",
        ],
        [
            "a support process for an online shop that grows from ten to a hundred tickets a day",
            "a guide that helps new support agents in their first week",
            "a plan for support during the holiday season",
            "a help center for a banking app",
        ],
    ),
    "accountant": RoleQuestions(
        [
            "What is the difference between a balance sheet and an income statement?",
            "What does double-entry bookkeeping mean? Show me with one simple purchase.",
            "What is the difference between profit and cash?",
            "What is depreciation, and why do companies record it?",
            "What do you check on an invoice before you book it?",
            "What is the difference between accounts payable and accounts receivable?",
        ],
        [
            "How do you decide whether a cost is an expense or an asset?",
            "When should revenue be recognized? Use a yearly subscription as the example.",
            "Which internal controls would you want in a small company, and why?",
            "How can a profitable company run out of money?",
            "What is materiality, and how does it change the way you work?",
            "How do you estimate a provision when the final amount is unknown?",
        ],
        [
            "The bank balance and your books do not match. How do you find the difference?",
            "You find an invoice that was paid twice. What do you do?",
            "Walk me through the steps you would take to close a month.",
            "A colleague hands you a receipt with no date on it. What do you do?",
            "How do you avoid mistakes when you enter hundreds of similar documents?",
            "A supplier calls and asks to change their bank account. What do you do?",
        ],
        [
            "Your manager asks you to move a cost into next year to improve the result. What do you do?",
            "The monthly close takes twelve days. How do you bring it down to five?",
            "You discover an error in a report that was already sent to the bank. What are your next steps?",
            "How would you explain a sudden drop in margin to a director who is not a finance person?",
            "How do you prepare a team for an external audit?",
            "Customers pay later every month. How would you improve the cash position?",
        ],
        [
            "a monthly closing process for a company with three branches",
            "an expense policy for a team that travels a lot",
            "a cash flow forecast for a seasonal business",
            "a move from spreadsheets to accounting software",
        ],
    ),
    "hr_recruiter": RoleQuestions(
        [
            "What makes a job advert attract the right people?",
            "What do you look for in the first minute with a resume?",
            "What is the difference between an open question and a leading one? Give an example of each.",
            "Which questions must a recruiter not ask, and why?",
            "How do you reject a candidate in a respectful way?",
            "What should a new employee experience on the first day?",
        ],
        [
            "How do you make interviews fair when five different managers run them?",
            "Which hiring numbers do you follow, and which of them can mislead you?",
            "How do you find people who are not looking for a job?",
            "Why do unstructured interviews often lead to bad hiring decisions?",
            "How do you work out a fair salary range for a new position?",
            "How do you find out why people leave, when exit interviews are polite?",
        ],
        [
            "A manager wants to hire a friend for an open position. What do you do?",
            "A good candidate has another offer and must decide tomorrow. How do you act?",
            "Nobody has applied for a position in three weeks. What do you change?",
            "A candidate is excellent on paper and weak in the interview. How do you decide?",
            "Two colleagues complain about each other. What do you do first?",
            "A candidate asks why they were rejected. What do you tell them?",
        ],
        [
            "Half of the new hires leave within six months. How do you investigate?",
            "A manager rejects every candidate you bring. How do you handle it?",
            "An employee reports harassment but asks you to tell nobody. What do you do?",
            "The company must cut ten jobs. How do you prepare the conversations?",
            "How would you hire twenty people in two months without lowering the bar?",
            "A top performer treats colleagues badly. What do you advise their manager?",
        ],
        [
            "a hiring process for a company that grows from twenty to sixty people",
            "an onboarding program for people who work remotely",
            "an internship program with a local university",
            "a yearly review process that people do not hate",
        ],
    ),
    "office_administrator": RoleQuestions(
        [
            "How do you organize a day when every request sounds urgent?",
            "What do you need to know before you book a meeting for eight people?",
            "How do you file documents so that others can find them?",
            "What makes a good first impression at a reception desk?",
            "Which information should never be left on a desk or shared by phone?",
            "How do you take notes in a meeting so that they are useful later?",
        ],
        [
            "How do you choose between two suppliers with similar prices?",
            "How do you keep an office budget under control during the year?",
            "Which office processes would you automate first, and which would you leave alone?",
            "How do you handle confidential information that people try to get out of you?",
            "How do you measure whether an office runs well?",
            "How do you introduce a new rule that people will not like?",
        ],
        [
            "Two managers book the same room at the same time. What do you do?",
            "A visitor arrives angry and has no appointment. How do you handle it?",
            "The printer, the internet and the coffee machine fail on the same morning. Where do you start?",
            "Your manager's flight is cancelled an hour before departure. What do you do?",
            "You sent a document to the wrong person. What now?",
            "A colleague keeps asking you to do their work. How do you respond?",
        ],
        [
            "The office must move to a new address in six weeks. How do you plan it?",
            "Costs for supplies rose by 40% this year. How do you find out why?",
            "A supplier fails you two days before a big event. What do you do?",
            "Half of the team works remotely. How do you keep the office useful and fair?",
            "You suspect that someone is taking office supplies home. How do you act?",
            "You lead two assistants who do not talk to each other. What do you do?",
        ],
        [
            "a company event for a hundred and fifty people",
            "a system for visitors, deliveries and keys in a busy office",
            "a handbook that lets someone replace you for two weeks",
            "a travel booking process for a team of thirty",
        ],
    ),
}

INTRO_QUESTIONS = [
    "To start, tell me about yourself and why you want this role.",
    "To start, walk me through the path that brought you to this role.",
    "First, what are you working on or studying now, and what part of it do you enjoy most?",
    "Let's start simple: what should I know about you that is relevant for this job?",
    "To begin, which of your projects or experiences prepared you best for this role?",
    "To warm up, what attracted you to this field, and what keeps you in it?",
]

WRAP_UP_QUESTIONS = [
    "We are almost done. Which answer today would you like to improve, and how?",
    "Last question: what would you want to learn in your first three months here?",
    "Before we finish, what did I not ask that I should know about you?",
    "To close, why should the team choose you over someone with similar experience?",
    "Final question: what would make you turn down this job?",
    "We are at the end. What questions would you ask me about the team and the work?",
]

EXPERIENCE_QUESTIONS = [
    "Tell me about a piece of work you are proud of. What was your part in it?",
    "Tell me about something you had to learn quickly. How did you go about it?",
    "Which of your past projects taught you the most, and why?",
    "Describe a problem you solved that nobody asked you to solve.",
    "Tell me about a goal you set for yourself. How did you track it?",
    "Tell me about a decision you made with very little information.",
    "Describe something you improved. How do you know that it got better?",
    "Tell me about a time you had to finish a task that bored you.",
]

TEAMWORK_QUESTIONS = [
    "Tell me about a disagreement with a teammate. How did it end?",
    "How do you ask for help, and when do you decide it is time to ask?",
    "Tell me about a time you helped someone else succeed.",
    "How do you work with someone whose style is the opposite of yours?",
    "Tell me about a time you had to convince someone who did not have to listen to you.",
    "Describe a team you enjoyed being part of. What made it work?",
    "A teammate is not doing their share. What do you do?",
    "Tell me about a misunderstanding at work or in a group project. How did you clear it up?",
]

HARD_SITUATION_QUESTIONS = [
    "Describe a mistake you made and what you changed afterwards.",
    "Tell me about a time when you had too much to do. How did you choose?",
    "Describe a time when you received hard feedback. What did you do with it?",
    "Tell me about a promise or deadline you could not keep. What did you do?",
    "Describe a time when plans changed at the last moment. How did you react?",
    "Tell me about a time you had to deliver bad news.",
    "When did you last change your mind about something important? What convinced you?",
    "Tell me about a project that failed. What was your part in that?",
]

LEADERSHIP_QUESTIONS = [
    "Tell me about someone you helped to grow. What did you do?",
    "Describe a decision you made that was unpopular with the team.",
    "How do you give difficult feedback to someone more experienced than you?",
    "Tell me about a time you stopped a project or argued for stopping it.",
]

REQUIREMENT_QUESTIONS = [
    "Which requirements matter most here, and which would you leave out of a first version?",
    "Who uses this, and what do they do with it on a normal day?",
    "Which numbers would you want to know before you choose a solution?",
    "Which assumptions are you making, and which of them worries you most?",
    "What would make this project a failure even if everything technically works?",
]

ARCHITECTURE_QUESTIONS = [
    "Describe the main parts and how they work together.",
    "Pick the riskiest part and go one level deeper.",
    "How would you know that it works once real people use it?",
    "What information do you need to keep, and where does it live?",
    "Walk me through one typical request or task from start to finish.",
    "Which part would you build first, and which would you buy or reuse?",
]

TRADE_OFF_QUESTIONS = [
    "What breaks first when usage grows ten times?",
    "What would you simplify if you had half the time?",
    "Which decision here would be the hardest to change later?",
    "Where did you choose speed over quality, and how would you pay that back?",
    "What is the strongest argument against your design?",
    "How would your plan change if the budget were cut in half?",
]

CASE_QUESTIONS = [
    "How would you check that your solution to that case really works?",
    "What would you do differently in that case if you had only two weeks?",
    "What is the weakest point of the approach you just described?",
]

# Demo mode fills in one skill from the profile.
SKILL_QUESTIONS = [
    "Your profile mentions {skill}. Tell me about a time you used it and what was hard.",
    "You list {skill}. What is one thing about it that beginners usually get wrong?",
    "I see {skill} in your profile. When would you choose not to use it?",
    "You know {skill}. How would you prove that to me with one example from your work?",
]

GREETINGS = [
    "Hi, I'm Alex. Thanks for joining.",
    "Hello, my name is Alex and I'll be your interviewer today.",
    "Good to meet you, I'm Alex. Let's get started.",
    "Hi, Alex here. Thanks for making the time.",
]

FOLLOW_UPS = [
    "Can you go deeper? Give me a concrete example and explain your reasoning.",
    "That was brief. What exactly did you do, or what would you do, step by step?",
    "Why that? What other option did you consider, and why did you reject it?",
    "How would you know that it worked? Tell me what you would measure or check.",
    "Let's make it specific. Imagine it happens tomorrow: what is your first step, and the next?",
    "What could go wrong with that, and how would you notice?",
    "Explain that again, this time for someone who does not know the topic.",
]

FIRST_REDIRECTS = [
    "That does not look like an answer, so I can't work with it. Let's try again.",
    "I can't make sense of that, so it does not count. Here is the question again.",
    "That is not something I can assess. Take a moment and try once more.",
]

SECOND_REDIRECTS = [
    "That is still not an answer. If it happens again, I will end the interview. Once more:",
    "Again, there is nothing here that I can assess. One more like this and we stop. The question was:",
]

ENDINGS_AFTER_REDIRECTS = [
    "I'm going to stop the interview here, because I'm not getting real answers. Come back when you are ready.",
    "Let's end it here. I asked three times and did not get a real answer. You can start again whenever you like.",
]

CLOSINGS = [
    "Thank you, that is everything from me. Your report is ready.",
    "That was my last question. Thanks for your time, your report is ready.",
    "We are done. Thank you for talking it through with me. You can open your report now.",
]

# Ways to ask, given to Claude one at a time so that questions do not all have the same shape.
TECHNICAL_ANGLES = [
    "a realistic situation from this job, with one or two concrete details",
    "something is broken, and the candidate has to find the cause",
    "a choice between two options under a constraint such as time, money or scale",
    "a flawed decision that a colleague made, which the candidate has to review",
    "a rough estimate, where the reasoning matters more than the number",
    "an explanation for someone who does not know the field",
    "a changed condition in something the candidate said earlier",
    "what the candidate would do first with very little time",
    "the reason behind a common practice, not its definition",
]

BEHAVIORAL_ANGLES = [
    "one specific event and what the candidate personally did",
    "a short hypothetical situation at work, and how the candidate would act",
    "how a teammate or teacher would describe what happened",
    "what the candidate would do differently now",
    "a hard choice where both options had a real cost",
]
