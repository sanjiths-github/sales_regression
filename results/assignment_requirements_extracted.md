# Original assignment extraction



Extracted verbatim from all body paragraphs and tables, in document order.



A company wants to understand how its advertising expenditure across different media channels influences product sales. Historical data are available for TV, Radio and Newspaper advertising. The objective is to develop a regression model that predicts sales from advertising expenditure.

The company is not interested merely in obtaining the highest training accuracy. It wants a model that generalizes well to unseen data. You must investigate alternative regression models and carry out systematic model selection.

Use the publicly available Advertising dataset from the Introduction to Statistical Learning (ISLR) resources. Download the CSV file from:

https://www.statlearning.com/s/Advertising.csv

Variables in the dataset:

Variable | Description

TV | TV advertising expenditure (thousands of dollars)

Radio | Radio advertising expenditure (thousands of dollars)

Newspaper | Newspaper advertising expenditure (thousands of dollars)

Sales | Product sales (thousands of units); target variable

 

Task 1: Exploratory Data Analysis	

Load the Advertising dataset and perform the following:

1.       Display the first 10 observations.

2.       Compute the mean, standard deviation, minimum and maximum for each variable.

3.       Generate a correlation matrix.

4.       Plot scatter plots between each advertising channel and Sales.

5.       Identify which advertising channel has the strongest linear relationship with Sales.

Answer the following questions:

• Which advertising channel appears to have the strongest relationship with Sales?

• Are there any indications of nonlinear relationships?

• Are the three input features strongly correlated with each other?

Task 2: Simple and Multiple Linear Regression

Implement the following models.

Model 1 – Simple linear regression: use only TV expenditure:  Sales = β₀ + β₁ TV

Model 2 – Multiple linear regression: use all three advertising variables:  Sales = β₀ + β₁ TV + β₂ Radio + β₃ Newspaper

6.       Train each model using 80% of the data and evaluate it on the remaining 20%.

7.       Report training R², testing R², training RMSE and testing RMSE.

8.       Interpret the regression coefficients.

• Does adding more input features necessarily improve test-set performance?

Task 3: Polynomial Regression and Model Complexity

Investigate whether increasing polynomial order improves prediction accuracy. Use all three input variables and construct polynomial features, including interaction terms.

Model | Polynomial order | Number of features (excluding bias)

P1 | 1 | 3

P2 | 2 | 9

P3 | 3 | 19

P4 | 4 | 34

P5 | 5 | 55

 

For example, the second-order model is:

Sales = β₀ + β₁TV + β₂Radio + β₃Newspaper
+ β₄TV² + β₅Radio² + β₆Newspaper²
+ β₇(TV × Radio) + β₈(TV × Newspaper)
+ β₉(Radio × Newspaper)

9.       Generate polynomial features using sklearn.preprocessing.PolynomialFeatures.

10.    Train models for polynomial orders 1 through 5.

11.    Calculate training and testing R².

12.    Calculate training and testing RMSE.

13.    Plot training and testing errors against polynomial order.

Answer the following questions:

• Does training R² increase with polynomial order?

• Does testing R² also increase?

• At which polynomial order does overfitting become evident?

• Which polynomial order would you select, and why?

Task 4: Model Selection Using K-Fold Cross-Validation 

A single train-test split may produce misleading results. Use 5-fold cross-validation to select the polynomial order.

14.    For polynomial orders 1 through 5, generate polynomial features.

15.    Perform 5-fold cross-validation.

16.    Calculate the mean validation RMSE.

17.    Calculate the standard deviation of validation RMSE.

Use the following selection criterion:

p* = arg minₚ∈{1,2,3,4,5} RMSE_CV(p)

Polynomial order | Mean CV RMSE | Standard deviation

1 |   |  

2 |   |  

3 |   |  

4 |   |  

5 |   |  

 

Answer the following questions:

•  Which polynomial order has the lowest cross-validation error?

•  Is the model selected using cross-validation the same as the model selected using the test set?

•  Why should the test set not be repeatedly used for model selection?

Important: Use a Scikit-learn Pipeline so that preprocessing and feature transformations are fitted independently within each cross-validation fold.

5. Overall Model Comparison

Prepare a final comparison table using the same held-out test set for all candidate models.

Model | Train R² | Test R² | Test RMSE | CV RMSE

Simple linear regression |   |   |   |  

Multiple linear regression |   |   |   |  

Polynomial order 2 |   |   |   |  

Polynomial order 3 |   |   |   |  

Polynomial order 4 |   |   |   |  

Polynomial order 5 |   |   |   |  

  |   |   |   |  

  |   |   |   |  

 

Select the final model and justify your selection based on generalization performance, complexity and interpretability.

6. Submission

·       Python Jupyter Notebook (.ipynb).

·       A short technical report (5–8 pages) with all required plots and comparison tables, a final recommendation identifying the best regression model. The report must explain the model selection decisions rather than simply reporting numerical results.

