from NorenRestApiPy.NorenApi import  NorenApi
from threading import Timer
import pandas as pd
import time
import concurrent.futures
import streamlit as st
from datetime import datetime
api = None




class ShoonyaApiPy(NorenApi):
    def __init__(self):
        NorenApi.__init__(self, host='https://api.shoonya.com/NorenWClientWeb/', websocket='wss://api.shoonya.com/NorenWSWeb/')        
        global api
        api = self



def shoonya_login(super_token: str):
    import pyotp
    import logging
    import os

    super_token = super_token.strip()
    if not super_token:
        raise ValueError("A supertoken must be provided to log in.")

    logging.basicConfig(level=logging.DEBUG)

    userid='FA51997'
    password='Harsha@1212'
    api=ShoonyaApiPy()
    api.set_session(userid,password,super_token)

    return api



def get_results(api):
    print('start')
    print('api',api)
    print("end")
    lastBusDay = datetime(2026,10,27)
    lastBusDay = lastBusDay.replace(hour=0, minute=0, second=0, microsecond=0)
    banknifty_token='26009'
    nifty_future_token='35006'
    banknifty_future_token='35012'
    results = api.get_time_price_series(exchange='NSE', token='26000', starttime=lastBusDay.timestamp(), interval=5)

    

    return results


# api=shoonya_login()
# print("api",api)


def get_stock_results(api,stock_token):
    lastBusDay = datetime(2026,10,27)
    lastBusDay = lastBusDay.replace(hour=0, minute=0, second=0, microsecond=0)
    results = api.get_time_price_series(exchange='NSE', token=stock_token, starttime=lastBusDay.timestamp(), interval=15)

    return results

# print(get_stock_results(api,'22'))



def get_option_token(api,script):
    res=api.searchscrip(exchange='NFO', searchtext=script)
    print(script)
    
    token=res['values'][0]['token']
    print(token)
    return token


def get_option_data(api,i,option,number,expiry_date):
    expiry = expiry_date.strftime('%d%b').upper()
    if option=='PE':
        number=number+(i*50)
        script=expiry+' NIFTY '+str(number) +' PE'
    else:
        number=number-(i*50)
        script=expiry+' NIFTY '+str(number) +' CE'

    token=get_option_token(api,script)
    
    lastBusDay = datetime(2026,10,27)
    lastBusDay = lastBusDay.replace(hour=0, minute=0, second=0, microsecond=0)
    results = api.get_time_price_series(exchange='NFO', token=token, starttime=lastBusDay.timestamp(), interval=5)
    
    return results

# def get_current_position(api):
#     ret = api.get_positions()
#     if ret:
#         for pos in ret:
#             if pos['netqty']!='0':
#                 symbol=pos['tsym']
#                 buy=symbol[-6]
#                 if buy=='C':
#                     return 'buy',symbol,pos['netqty']
#                 elif buy=='P':
#                     return 'sell',symbol,pos['netqty']
                
#     return '','',0


# def get_ltp(api,position,level):
#     exch  = 'NFO'
#     token = '57133'
#     ret = api.get_quotes(exchange=exch, token=token)
#     ltp=int(float(ret['lp']))

#     if position=='buy':
#         if ltp>=level:
#             st.write(f'target achieved at {ltp}. exiting!!!')
#             p,tsym,q=get_current_position(api)
#             cancel_and_exit(api)
#             if tsym:
#                 exit_order(api,tsym)
#                 st.write('Squared off ',tsym)

#             return True 
#         return False 
#     else:
#         if ltp<=level:
#             st.write(f'target achieved at {ltp}. exiting!!!')
#             p,tsym,q=get_current_position(api)
#             cancel_and_exit(api)
#             if tsym:
#                 exit_order(api,tsym)
#                 st.write('Squared off ',tsym)
            
#             return True 
#         return False 
    
# def cancel_and_exit(api):
#     ret = api.get_order_book()
#     if ret:
#         for r in ret:
#             status=r['status']
#             orderno=r['norenordno']
#             if status=='OPEN':
#                 ret = api.cancel_order(orderno=orderno)

    
# def exit_order(api,strike):
    
#     res=api.searchscrip(exchange='NFO', searchtext=strike)
#     token=res['values'][0]['token']
#     ret = api.get_quotes(exchange='NFO', token=token)
#     price=float(ret['lp'])
#     ret = api.place_order(buy_or_sell='S', product_type='M',
#                         exchange='NFO', tradingsymbol=strike, 
#                         quantity=75, discloseqty=0,price_type='LMT', price=price, trigger_price=0,
#                         retention='DAY', remarks='my_order_001')


# def execute_order(api,strike):
    
#     res=api.searchscrip(exchange='NFO', searchtext=strike)
#     token=res['values'][0]['token']
#     ret = api.get_quotes(exchange='NFO', token=token)
#     price=float(ret['lp'])
#     ret = api.place_order(buy_or_sell='B', product_type='M',
#                         exchange='NFO', tradingsymbol=strike, 
#                         quantity=75, discloseqty=0,price_type='LMT', price=price, trigger_price=0,
#                         retention='DAY', remarks='my_order_001')
    
#     ret = api.place_order(buy_or_sell='S', product_type='M',
#                         exchange='NFO', tradingsymbol=strike, 
#                         quantity=75, discloseqty=0,price_type='SL-LMT', price=price-30, trigger_price=price-28,
#                         retention='DAY', remarks='my_order_001')
    
#     st.write(strike)

# def get_mtm(api):
#     ret = api.get_positions()
#     mtm = 0
#     pnl = 0
#     day_m2m=0
#     if ret:
#         for i in ret:
#             mtm += float(i['urmtom'])
#             pnl += float(i['rpnl'])
#             day_m2m = mtm + pnl
#     return day_m2m



