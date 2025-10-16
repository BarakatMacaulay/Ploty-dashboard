# Imports
import pandas as pd
import dash
import dash_bootstrap_components as dbs
from dash import dcc, Input, Output,html
import plotly.express as px


#loading data
def load_data():
    df = pd.read_csv("/Users/macbook/Desktop/BARRYMAC/Health_care/Data/healthcare.csv")
    df['Billing Amount'] = pd.to_numeric(df['Billing Amount'],errors='coerce')
    df['Date of Admission'] = pd.to_datetime(df['Date of Admission'])
    df['YearMonth'] = df['Date of Admission'].dt.to_period('M')
    return df

df = load_data()

num_records = len(df)
avg_billing = df['Billing Amount'].mean()
avg_age = df['Age'].mean()

# Creating a web app
app = dash.Dash(__name__, external_stylesheets=[dbs.themes.BOOTSTRAP, '/Users/macbook/Desktop/BARRYMAC/Health_care/assets/style.css'])

# App layout and Design
app.layout = dbs.Container([
    dbs.Row(
        dbs.Col(html.H1('Healthcare Dashboard'), width=15, className='text-center my-5')),

    #Hospital statistics
    dbs.Row([
        dbs.Col(html.Div(f'Total Patient Records: {num_records}', className='text-center my-3 top-text'), width=4),
        dbs.Col(html.Div(f'Average Billing Amount: {avg_billing:,.2f}', className='text-center my-3 top-text'), width=4),
        dbs.Col(html.Div(f'Average Age: {avg_age}', className='text-center my-3 top-text'), width=4)
    ], className='mb-5'),

    # Male or Female Demograhics
    dbs.Row([
        dbs.Col([
            dbs.Card([
                dbs.CardBody([
                    html.H4('Patient Demographics', className='card-title'),
                    dcc.Dropdown(
                        id='gender-filter',
                        options=[{"label":gender, "value": gender} for gender in df['Gender'].unique()],
                        value=None,
                        placeholder= 'Select a Gender'
                    ),
                    dcc.Graph(id="age-distribution")
                ])
            ])
        ], width=6),

        dbs.Col([
            dbs.Card([
                dbs.CardBody([
                    html.H4('Medical Condition Distribution', className='card-title'),
                    dcc.Graph(id="Condition-distribution")
                ])
            ])
        ],width=6)

    ]),

    # Insurance Provided
    dbs.Row([
        dbs.Col([
            dbs.Card([
                dbs.CardBody([
                    html.H4('Insurance Provided Comparison', className='card-title'),
                    dcc.Graph(id="Insurance-Comparison")
                ])
            ])
        ], width=12)
    ]),
    
    # Billing Distribution
    dbs.Row([
        dbs.Col([
            dbs.Card([
                dbs.CardBody([
                    html.H4('Billing Amount Distribution', className='card-title'),
                    dcc.Slider(
                        id="billing_slider",
                        min=df['Billing Amount'].min(),
                        max=df['Billing Amount'].max(),
                        value=df['Billing Amount'].median(),
                        marks={int(value):f"${int(value)}"for value in df['Billing Amount'].quantile([0,0.25,0.75,1]).values},
                        step=100 
                        ),
                    dcc.Graph(id="billing_distribution")
                ])
            ])
        ], width=12)
    ]),

    # Trends in Admission
    dbs.Row([
        dbs.Col([
            dbs.Card([
                dbs.CardBody([
                    html.H4('Trends in Admission', className='card-title'),
                    dcc.RadioItems(
                        id='chart-type',
                        options=[{"label":'line Chart', "value": 'line'},{"label":'Bar Chart', "value": 'bar'},{"label":'Hist', "value": 'Histogram'}],
                        value='line',
                        inline=True,
                        className='mb-4' ),

                    dcc.Dropdown(
                        id='condition-filter',
                        options=[{"label":condition, "value": condition} for condition in df['Medical Condition'].unique()],
                        value=None,
                        placeholder= 'Select a Medical Condition'
                    ),
                    dcc.Graph(
                        id='admission-trends'
                    )
                ])
            ])
        ], width=12)
    ]),
],fluid=True)

# Create our callbacks
@app.callback(
    Output("age-distribution", 'figure'),
    Input('gender-filter', 'value')
)
def update_distribution(selected_gender):
    if selected_gender:
        filtered_df =df[df['Gender'] == selected_gender]
    else:
        filtered_df = df

    if filtered_df.empty:
        return{}
        
    fig =px.histogram(
        filtered_df,
        x='Age',
        nbins=10,
        color='Gender',
        title= 'Age Distribution by Gender',
        color_discrete_sequence=["#636EFA","#EF5538"]
    )

    return fig


# Medical Condition Distribution
@app.callback(
    Output("Condition-distribution", 'figure'),
    Input('gender-filter', 'value')
)
def update_distribution(selected_gender):
    filtered_df =df[df['Gender'] == selected_gender] if selected_gender else df
    fig = px.pie(filtered_df,names='Medical Condition', title='Medical Condition Distribution')
    return fig


# Insurance Provider Comparison
@app.callback(
    Output("Insurance-Comparison", 'figure'),
    Input('gender-filter', 'value')
)

def update_insurance(selected_gender):
    filtered_df =df[df['Gender'] == selected_gender] if selected_gender else df
    fig = px.bar(
        filtered_df,x='Insurance Provider', y='Billing Amount',color="Medical Condition",
        barmode='group',
        title=" Insurance Provider Price Comparison",
        color_discrete_sequence=px.colors.qualitative.Set2
        )
    return fig


# Billing Distribution
@app.callback(
    Output("billing_distribution", 'figure'),
    [Input('gender-filter', 'value'),
     Input('billing_slider', 'value')]
)

def update_insurance(selected_gender, slider_value):
    filtered_df =df[df['Gender'] == selected_gender] if selected_gender else df
    filtered_df = filtered_df[filtered_df['Billing Amount'] <= slider_value]

    fig = px.histogram(filtered_df, x='Billing Amount', nbins=10, title="Billing Amount Distribution")
    return fig


# Trends in Admission
@app.callback(
    Output("admission-trends", 'figure'),
    [Input('chart-type', 'value'),
     Input('condition-filter', 'value')]
)
def update_admission(chart_type, selected_condition):
    filtered_df =df[df['Medical Condition'] == selected_condition] if selected_condition else df

    trend_df = filtered_df.groupby('YearMonth').size().reset_index(name='Count')
    trend_df['YearMonth'] = trend_df['YearMonth'].astype(str)

    if chart_type == 'line':
        fig = px.line(trend_df, x='YearMonth', y='Count', title='Admission Trends over Time')
    elif chart_type == 'Histogram':
        fig = px.histogram(trend_df, x='YearMonth', y='Count', title='Admission Trends over Time')
    else:
        fig = px.bar(trend_df, x='YearMonth', y='Count', title='Admission Trends over Time')
  
    return fig




if __name__ == '__main__':
    app.run(debug=True)