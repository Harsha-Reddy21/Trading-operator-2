import streamlit as st
import os
import pandas as pd 
import io
import os

from shoonya_login import shoonya_login
from shoonya_login import get_results,get_stock_results

nifty_future_token='35006'
from shoonya_login import get_results,get_stock_results,get_option_data,get_ltp,get_current_position,cancel_and_exit,exit_order,execute_order,get_mtm
import shutil

from datetime import datetime, timedelta
import time
# final_data=pd.read_csv('finaldata_23_oct.csv')
import pytz

# Define IST timezone
ist = pytz.timezone('Asia/Kolkata')

# Get current time in IST
current_time_ist = datetime.now(ist)
import pickle

from get_df import get_data
from collections import defaultdict

from datetime import datetime
st.title("Main Page")
import time


st.write("Here are the results:")
super_token = st.text_input("Enter your Shoonya supertoken", type="password")
if not super_token.strip():
    st.info("Enter your Shoonya supertoken to continue.")
    st.stop()

api = shoonya_login(super_token)
print('api',api)
k=0

# Input fields
# support = st.number_input("Enter Support")
# resistance= st.number_input("Enter Resistance")
# profit= st.number_input("Enter Profit")
# options = [True, False]
# trade= st.selectbox("Select an option:", options)
def get_roundoff(number):
    rem=number%50
    if rem>37.5:
        low=number-rem +50
        high=number-rem+50
    elif rem<12.5:
        low=number-rem
        high=number-rem 
    else:
        low=number-rem 
        high=number-rem+50
    return low,high
def get_strike(number):
    rem=number%100
    if rem>50:
        strike=number-rem+100
    else:
        strike=number-rem
    
    return strike

# if st.button("Enter"):  # Acts as a submit button
#     support,resistance,profit=int(support),int(resistance),float(profit)
#     st.write('Trading ',trade)
#     st.write('support: ',support)
#     st.write('resistance: ',resistance)
while True:
    mtm=get_mtm(api)
    st.write('MTM',mtm)
    ist = pytz.timezone('Asia/Kolkata')
    current_time_ist = datetime.now(ist)
    print('current_time_ist',current_time_ist)
    # Extract minute and second
    minute = current_time_ist.minute
    second = current_time_ist.second
    hour=current_time_ist.hour
    minute=minute%5
    # current_position=get_current_position(api)
    # p,tsym,q=current_position
    
    
    
    nifty_data=get_results(api)
    # print("nifty data",nifty_data[0])
    data=pd.DataFrame(nifty_data)
    high=nifty_data[0]['inth']
    low=nifty_data[0]['intl']
    ltp=nifty_data[0]['intc']
    current_time=nifty_data[0]['time']
    data.to_csv(f"options/nifty_future.csv")

    if k==0:
        top=20
    else:
        top=4


    number=int(float(ltp))
    lower_strike,higher_strike=get_roundoff(number)
    
    
    for i in range(-top,top+1):
        # if trade and p:
        #     if p=='buy':
        #         is_achieved=get_ltp(api,p,resistance)
        #         if is_achieved:
        #             break 
        #     else:
        #         is_achieved=get_ltp(api,p,support)
        #         if is_achieved:
        #             break
        
        #####PE
        results=get_option_data(api,i,'PE',higher_strike)
        df=pd.DataFrame(results)
        title=results[0]['time']
        time_obj = datetime.strptime(title, "%d-%m-%Y %H:%M:%S")

        title = time_obj.strftime("%d-%m-%Y-%H-%M-%S")
        title=str(higher_strike+(i*50))+'PE'
        df.to_csv(f'options/{title}.csv')



        # if trade and p:
        #     if p=='buy':
        #         is_achieved=get_ltp(api,p,resistance)
        #         if is_achieved:
        #             break 
        #     else:
        #         is_achieved=get_ltp(api,p,support)
        #         if is_achieved:
        #             break

        #####CE
        results=get_option_data(api,i,'CE',lower_strike)
        df=pd.DataFrame(results)
        title=results[0]['time']
        time_obj = datetime.strptime(title, "%d-%m-%Y %H:%M:%S")

        title = time_obj.strftime("%d-%m-%Y-%H-%M-%S")
        title=str(lower_strike-(i*50))+'CE'
        df.to_csv(f'options/{title}.csv')


    
            
            
        
        
        st.write('Current time- ',current_time)
        nifty_data=get_results(api)
        data=pd.DataFrame(nifty_data)
        data.to_csv(f"options/nifty_future.csv")
        
        data=get_data(lower_strike,higher_strike)
        st.write(data)
        data.to_csv("options/final_data.csv")
        k+=1
        time.sleep(30)
    #     while hour>=10 and hour<15 and minute>=4:
        
    #         if second>=30:
    #             # p,tsym,q=current_position
    #             system_data=data['buy_sell']
    #             st.write('signal',system_data[0])
    #             if system_data[0]=='':
    #                 st.write('second signal',system_data[1])
    #                 if system_data[1]=='sell' or system_data[1]=='buy':
    #                     st.write('Executing our logic')
    #                     nifty_data_latest=get_results(api)
    #                     nifty_data_latest=pd.DataFrame(nifty_data_latest)
    #                     difference=int(float(nifty_data_latest['intc'][0]))-int(float(nifty_data_latest['intc'][1]))
    #                     close=int(float(nifty_data_latest['intc'][0]))
    #                     strike=get_strike(close)
    #                     if difference>0:
    #                         new_position='sell'
    #                         if p!='sell':
    #                             cancel_and_exit(api)
    #                             if tsym:
    #                                 exit_order(api,tsym)
    #                                 st.write('Squared off ',tsym)
    #                             strike=strike+200
    #                             script=f"NIFTY17APR25P{strike}"
    #                             execute_order(api,script)
    #                             st.write('Executed ',script)

    #                     else:
    #                         new_position='buy'
    #                         if p!='buy':
    #                             cancel_and_exit(api)
    #                             if tsym:
    #                                 exit_order(api,tsym)
    #                                 st.write('Squared off ',tsym)
    #                             strike=strike-200
    #                             script=f"NIFTY17APR25C{strike}"
    #                             execute_order(api,script)
    #                             st.write('Executed ',script)
    #             time.sleep(30)
    #         if trade and p:
    #             if p=='buy':
    #                 is_achieved=get_ltp(api,p,resistance)
    #                 if is_achieved:
    #                     break 
    #             else:
    #                 is_achieved=get_ltp(api,p,support)
    #                 if is_achieved:
    #                     break
    #         time.sleep(1)

    #         current_time_ist = datetime.now(ist)
    #         minute = current_time_ist.minute
    #         minute=minute%5
    #         second = current_time_ist.second

    #     while minute<=2:
    #         if trade and p:
    #             if p=='buy':
    #                 is_achieved=get_ltp(api,p,resistance)
    #                 if is_achieved:
    #                     break 
    #             else:
    #                 is_achieved=get_ltp(api,p,support)
    #                 if is_achieved:
    #                     break
    #         time.sleep(1)

    #         current_time_ist = datetime.now(ist)
    #         minute = current_time_ist.minute
    #         minute=minute%5
    #         second = current_time_ist.second


          

    # st.write('exited')
        
