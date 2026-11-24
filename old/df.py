import pandas as pd
import numpy as np
from py_vollib.black_scholes.implied_volatility import implied_volatility
from collections import defaultdict
def get_roundoff_series(series):
    return series.apply(lambda x: x + (50 - x % 50) if x % 50 > 25 else x - (x % 50))



# final_data=pd.read_csv('finaldata_23_oct.csv')
# def get_option_signal(indices):
#         final_dict=defaultdict(int)
#         images=indices
#         view_table={
#             'Fully Bearish. Initiate the position':6,
#             'Fully Bullish. Initiate the position':6,
#             'Fully Bullish':4,
#             'Fully Bearish':4,
#             'Bullish':3,
#             'Bearish':3,
#             'Bullish consolidation. Initiate the position':6,
#             'Bearish consolidation. Initiate the position':6,
#             'Bullish consolidation':3,
#             'Bearish consolidation':3,
#             'nan-not':0
#             }

#         not_visited=['nannot','NAN',float('nan')]
            
#         for i in range(len(images)):
            
#             if final_data['Description'][images[i]] not in not_visited and not pd.isna(final_data['Description'][images[i]]):
#                 final_dict[final_data['Description'][images[i]]]+=(10-(i//3))*view_table[final_data['Description'][images[i]]]
                

#         total_value=0
#         for key in final_dict:
#             total_value+=final_dict[key]
#         percentages={}
#         for key in final_dict:
#             percentages[key]=round(final_dict[key]*100/total_value,2)
#         for key in final_dict:
#             if key=='Fully Bullish':
#                 if 'Fully Bullish. Initiate the position' in percentages:
#                     percentages['Fully Bullish. Initiate the position']+=percentages[key]
#                 else:
#                     percentages['Fully Bullish. Initiate the position']=percentages[key]
#                 del percentages[key]
#             elif key=='Fully Bearish':
#                 if 'Fully Bearish. Initiate the position' in percentages:
#                     percentages['Fully Bearish. Initiate the position']+=percentages[key]
#                 else:
#                     percentages['Fully Bearish. Initiate the position']=percentages[key]
#                 del percentages[key]
#             elif key=='Bullish consolidation. Initiate the position':
#                 if 'Bullish consolidation' in percentages:
#                     percentages['Bullish consolidation']+=percentages[key]
#                 else:
#                     percentages['Bullish consolidation']=percentages[key]
#                 del percentages[key]
#             elif key=='Bearish consolidation. Initiate the position':
#                 if 'Bearish consolidation' in percentages:
#                     percentages['Bearish consolidation']+=percentages[key]
#                 else:
#                     percentages['Bearish consolidation']=percentages[key]
#                 del percentages[key]
#         sorted_percentages = dict(sorted(percentages.items(), key=lambda item: item[1],reverse=True))

#         resultant_data=defaultdict(int)
#         for key in sorted_percentages.keys():
#             if 'Bullish' in key:
#                 resultant_data['buy']+=sorted_percentages[key]
#             elif 'Bearish' in key:
#                 resultant_data['sell']+=sorted_percentages[key]
        
#         return 'buy' if resultant_data['buy']>resultant_data['sell'] else 'sell'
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

def get_data(lower_strike,higher_strike):
    future_df=pd.read_csv("options/nifty_future.csv")
    
    future_df['rounded'] = get_roundoff_series(future_df['intc'])
    future_df=future_df[:500]




    def add_calls_and_puts(future_df):
        from collections import defaultdict
        final_data=defaultdict(list)
        def get_roundoff_series(series):
            return series.apply(lambda x: x + (50 - x % 50) if x % 50 > 25 else x - (x % 50))

        for k in range(300):
            roundoff=int(future_df['rounded'][k])
            ltp=future_df['intc'][k]


            nifty_5_df=future_df[k:k+5][::-1]


            final_data['ltp'].append(ltp)
            final_data['into'].append(future_df['into'][k])
            final_data['inth'].append(future_df['inth'][k])
            final_data['intl'].append(future_df['intl'][k])
            final_data['intc'].append(future_df['intc'][k])
            file=pd.read_csv(f"options/{roundoff}PE.csv")
            strike=roundoff
            file['oi_perc']=file['intoi']*1000/file['oi'].shift(-1)
            file['oi_perc']=file['oi_perc'].round(1)
            lower_strike,higher_strike=get_roundoff(ltp)
            final_data['lower_strike'].append(lower_strike)
            final_data['higher_strike'].append(higher_strike)
            data=file.iloc[k]
            final_data['price_PE'].append(roundoff)
            final_data['strike_PE'].append(f"{strike}PE")
            final_data['time_PE'].append(data['time'])
            final_data['into_PE'].append(data['into'])
            final_data['inth_PE'].append(data['inth'])
            final_data['intl_PE'].append(data['intl'])
            final_data['intc_PE'].append(data['intc'])
            final_data['intvwap_PE'].append(data['intvwap'])
            final_data['intv_PE'].append(data['intv'])
            final_data['intoi_PE'].append(data['intoi'])
            final_data['v_PE'].append(data['v'])
            final_data['oi_PE'].append(data['oi'])

            file2=pd.read_csv(f"options/{roundoff+50}PE.csv")
            data2=file2.iloc[k]
            final_data['price_PE2'].append(roundoff)
            final_data['strike_PE2'].append(f"{strike+50}PE")
            final_data['time_PE2'].append(data2['time'])
            final_data['into_PE2'].append(data2['into'])
            final_data['inth_PE2'].append(data2['inth'])
            final_data['intl_PE2'].append(data2['intl'])
            final_data['intc_PE2'].append(data2['intc'])
            final_data['intvwap_PE2'].append(data2['intvwap'])
            final_data['intv_PE2'].append(data2['intv'])
            final_data['intoi_PE2'].append(data2['intoi'])
            final_data['v_PE2'].append(data2['v'])
            final_data['oi_PE2'].append(data2['oi'])


            file3=pd.read_csv(f"options/{roundoff}CE.csv")
            data3=file3.iloc[k]
            final_data['price_CE'].append(roundoff)
            final_data['strike_CE'].append(f"{strike}CE")
            final_data['time_CE'].append(data3['time'])
            final_data['into_CE'].append(data3['into'])
            final_data['inth_CE'].append(data3['inth'])
            final_data['intl_CE'].append(data3['intl'])
            final_data['intc_CE'].append(data3['intc'])
            final_data['intvwap_CE'].append(data3['intvwap'])
            final_data['intv_CE'].append(data3['intv'])
            final_data['intoi_CE'].append(data3['intoi'])
            final_data['v_CE'].append(data3['v'])
            final_data['oi_CE'].append(data3['oi'])


            file4=pd.read_csv(f"options/{roundoff-50}CE.csv")
            data4=file4.iloc[k]
            final_data['price_CE2'].append(roundoff)
            final_data['strike_CE2'].append(f"{strike-50}CE")
            final_data['time_CE2'].append(data4['time'])
            final_data['into_CE2'].append(data4['into'])
            final_data['inth_CE2'].append(data4['inth'])
            final_data['intl_CE2'].append(data4['intl'])
            final_data['intc_CE2'].append(data4['intc'])
            final_data['intvwap_CE2'].append(data4['intvwap'])
            final_data['intv_CE2'].append(data4['intv'])
            final_data['intoi_CE2'].append(data4['intoi'])
            final_data['v_CE2'].append(data4['v'])
            final_data['oi_CE2'].append(data4['oi'])


            file5=pd.read_csv(f"options/{roundoff-100}CE.csv")
            data5=file5.iloc[k]
            final_data['price_CE3'].append(roundoff)
            final_data['strike_CE3'].append(f"{strike-100}CE")
            final_data['time_CE3'].append(data5['time'])
            final_data['into_CE3'].append(data5['into'])
            final_data['inth_CE3'].append(data5['inth'])
            final_data['intl_CE3'].append(data5['intl'])
            final_data['intc_CE3'].append(data5['intc'])
            final_data['intvwap_CE3'].append(data5['intvwap'])
            final_data['intv_CE3'].append(data5['intv'])
            final_data['intoi_CE3'].append(data5['intoi'])
            final_data['v_CE3'].append(data5['v'])
            final_data['oi_CE3'].append(data['oi'])


            file6=pd.read_csv(f"options/{roundoff+100}PE.csv")
            data6=file6.iloc[k]
            final_data['price_PE3'].append(roundoff)
            final_data['strike_PE3'].append(f"{strike+100}PE")
            final_data['time_PE3'].append(data6['time'])
            final_data['into_PE3'].append(data6['into'])
            final_data['inth_PE3'].append(data6['inth'])
            final_data['intl_PE3'].append(data6['intl'])
            final_data['intc_PE3'].append(data6['intc'])
            final_data['intvwap_PE3'].append(data6['intvwap'])
            final_data['intv_PE3'].append(data6['intv'])
            final_data['intoi_PE3'].append(data6['intoi'])
            final_data['v_PE3'].append(data6['v'])
            final_data['oi_PE3'].append(data6['oi'])

            file7=pd.read_csv(f"options/{roundoff+50}CE.csv")
            data7=file7.iloc[k]
            final_data['price_CE4'].append(roundoff)
            final_data['strike_CE4'].append(f"{strike+50}CE")
            final_data['time_CE4'].append(data7['time'])
            final_data['into_CE4'].append(data7['into'])
            final_data['inth_CE4'].append(data7['inth'])
            final_data['intl_CE4'].append(data7['intl'])
            final_data['intc_CE4'].append(data7['intc'])
            final_data['intvwap_CE4'].append(data7['intvwap'])
            final_data['intv_CE4'].append(data7['intv'])
            final_data['intoi_CE4'].append(data7['intoi'])
            final_data['v_CE4'].append(data7['v'])
            final_data['oi_CE4'].append(data7['oi'])


            file8=pd.read_csv(f"options/{roundoff-50}PE.csv")
            data8=file8.iloc[k]
            final_data['price_PE4'].append(roundoff)
            final_data['strike_PE4'].append(f"{strike-50}PE")
            final_data['time_PE4'].append(data8['time'])
            final_data['into_PE4'].append(data8['into'])
            final_data['inth_PE4'].append(data8['inth'])
            final_data['intl_PE4'].append(data8['intl'])
            final_data['intc_PE4'].append(data8['intc'])
            final_data['intvwap_PE4'].append(data8['intvwap'])
            final_data['intv_PE4'].append(data8['intv'])
            final_data['intoi_PE4'].append(data8['intoi'])
            final_data['v_PE4'].append(data8['v'])
            final_data['oi_PE4'].append(data8['oi'])    

            
            

            

        return final_data

    final_data=add_calls_and_puts(future_df)
    
    expiry_date = pd.to_datetime('19-06-2025 15:30:00', format='%d-%m-%Y %H:%M:%S')
    # def get_option_greeks(df):
    #     greeks_data=defaultdict(list)
    #     r=0.1
    #     df.to_csv('totalldf.csv')
        
    #     for i in range(len(df)):
    #         row_data=df.iloc[i]
    #         S=row_data['ltp']
    #         t=row_data['time_exp']
        
    #         # Ensure time value is positive to avoid math domain error
    #          # Small positive value
            
    #         try:
    #             price_ce=row_data['intc_CE']
    #             # Safer extraction of strike price
    #             try:
    #                 K_ce=int(row_data['strike_CE'][:5])
    #             except (ValueError, TypeError):
    #                 # If strike can't be parsed, use a default value
    #                 K_ce = S  # Use current price as a fallback
                
    #             iv_ce=implied_volatility(price_ce,S,K_ce,t,r,'c')
    #             greeks_data['iv_ce'].append(iv_ce)
                
    #             # Calculate delta for CE
    #             from py_vollib.black_scholes.greeks.analytical import delta
    #             delta_ce = delta('c', S, K_ce, t, r, iv_ce)
    #             greeks_data['delta_ce'].append(delta_ce)
    #         except Exception as e:
    #             # Handle any exceptions in calculation
    #             greeks_data['iv_ce'].append(0)
    #             greeks_data['delta_ce'].append(0)
            
    #         try:
    #             price_ce2=row_data['intc_CE2']
    #             # Safer extraction of strike price
    #             try:
    #                 K_ce2=int(row_data['strike_CE2'][:5])
    #             except (ValueError, TypeError):
    #                 K_ce2 = S
                
    #             iv_ce2=implied_volatility(price_ce2,S,K_ce2,t,r,'c')
    #             greeks_data['iv_ce2'].append(iv_ce2)
                
    #             # Calculate delta for CE2
    #             delta_ce2 = delta('c', S, K_ce2, t, r, iv_ce2)
    #             greeks_data['delta_ce2'].append(delta_ce2)
    #         except Exception as e:
    #             greeks_data['iv_ce2'].append(0)
    #             greeks_data['delta_ce2'].append(0)

    #         try:
    #             price_ce3=row_data['intc_CE3']
    #             # Safer extraction of strike price
    #             try:
    #                 K_ce3=int(row_data['strike_CE3'][:5])
    #             except (ValueError, TypeError):
    #                 K_ce3 = S
                
    #             iv_ce3=implied_volatility(price_ce3,S,K_ce3,t,r,'c')
    #             greeks_data['iv_ce3'].append(iv_ce3)
                
    #             # Calculate delta for CE3
    #             delta_ce3 = delta('c', S, K_ce3, t, r, iv_ce3)
    #             greeks_data['delta_ce3'].append(delta_ce3)
    #         except Exception as e:
    #             greeks_data['iv_ce3'].append(0)
    #             greeks_data['delta_ce3'].append(0)


    #         try:
    #             price_ce4=row_data['intc_CE4']
    #             try:
    #                 K_ce4=int(row_data['strike_CE4'][:5])
    #             except (ValueError, TypeError):
    #                 K_ce4 = S
                
    #             iv_ce4=implied_volatility(price_ce4,S,K_ce4,t,r,'c')
    #             greeks_data['iv_ce4'].append(iv_ce4)
                
    #             delta_ce4 = delta('c', S, K_ce4, t, r, iv_ce4)
    #             greeks_data['delta_ce4'].append(delta_ce4)
    #         except Exception as e:
    #             greeks_data['iv_ce4'].append(0)
    #             greeks_data['delta_ce4'].append(0)

                
                

    #         try:
    #             price_pe=row_data['intc_PE']
    #             # Safer extraction of strike price
    #             try:
    #                 K_pe=int(row_data['strike_PE'][:5])
    #             except (ValueError, TypeError):
    #                 K_pe = S
                
    #             iv_pe=implied_volatility(price_pe,S,K_pe,t,r,'p')
    #             greeks_data['iv_pe'].append(iv_pe)
                
    #             # Calculate delta for PE
    #             delta_pe = delta('p', S, K_pe, t, r, iv_pe)
    #             greeks_data['delta_pe'].append(delta_pe)
    #         except Exception as e:
    #             greeks_data['iv_pe'].append(0)
    #             greeks_data['delta_pe'].append(0)
            
    #         try:
    #             price_pe2=row_data['intc_PE2']
    #             # Safer extraction of strike price
    #             try:
    #                 K_pe2=int(row_data['strike_PE2'][:5])
    #             except (ValueError, TypeError):
    #                 K_pe2 = S
                
    #             iv_pe2=implied_volatility(price_pe2,S,K_pe2,t,r,'p')
    #             greeks_data['iv_pe2'].append(iv_pe2)
                
    #             # Calculate delta for PE2
    #             delta_pe2 = delta('p', S, K_pe2, t, r, iv_pe2)
    #             greeks_data['delta_pe2'].append(delta_pe2)
    #         except Exception as e:
    #             greeks_data['iv_pe2'].append(0)
    #             greeks_data['delta_pe2'].append(0)

    #         try:
    #             price_pe3=row_data['intc_PE3']
    #             # Safer extraction of strike price
    #             try:
    #                 K_pe3=int(row_data['strike_PE3'][:5])
    #             except (ValueError, TypeError):
    #                 K_pe3 = S
                
    #             iv_pe3=implied_volatility(price_pe3,S,K_pe3,t,r,'p')
    #             greeks_data['iv_pe3'].append(iv_pe3)
                
    #             # Calculate delta for PE3
    #             delta_pe3 = delta('p', S, K_pe3, t, r, iv_pe3)
    #             greeks_data['delta_pe3'].append(delta_pe3)
    #         except Exception as e:
    #             greeks_data['iv_pe3'].append(0)
    #             greeks_data['delta_pe3'].append(0)
            
    #         try:
    #             price_pe4=row_data['intc_PE4']
    #             try:
    #                 K_pe4=int(row_data['strike_PE4'][:5])
    #             except (ValueError, TypeError):
    #                 K_pe4 = S
                
    #             iv_pe4=implied_volatility(price_pe4,S,K_pe4,t,r,'p')
    #             greeks_data['iv_pe4'].append(iv_pe4)
                
    #             delta_pe4 = delta('p', S, K_pe4, t, r, iv_pe4)
    #             greeks_data['delta_pe4'].append(delta_pe4)
    #         except Exception as e:
    #             greeks_data['iv_pe4'].append(0)
    #             greeks_data['delta_pe4'].append(0)
                
    #     return greeks_data
        
    
    def assign_signal_oi(row):
        if row['combined_difference'] >40 or row['single_difference']>40:
            if row['combined_CE_change_oi_perc']<row['combined_PE_change_oi_perc']:
                return 'Bullish'
            else:
                return 'Bearish'
        else:
            return 'Hold'
        
    def assign_signal_oi_combined(row):
        if row['Previous_5_Sum'] >40:
            if row['combined_CE_change_oi_perc']<row['combined_PE_change_oi_perc']:
                return 'Bullish'
            else:
                return 'Bearish'
        else:
            return 'Hold'

    def new_position(row):
        if row['signal'] >0.69 and row['signal']<1.51:
            return 'New position'
        
        return '--'
    
    def get_operator_signal(row):
        avg_sum=row['avg_5']/5
        length=row['inth']-row['intl']
        difference=row['intc']-row['into']
        body=abs(row['intc']-row['into'])
        if length>2*avg_sum or body > 1.3*avg_sum:
            if difference>0:
                if row['3_ce_oi']<0 and row['3_pe_oi']>0:
                    return ''
                else:
                    return 'alert'
            else:
                if row['3_ce_oi']>0 and row['3_pe_oi']<0:
                    return ''
                else:
                    return 'alert'
        else:
            return ''

    def buy_sell_signal(row):
        
        if (row['signal']>0.33 and row['signal']<3):
            return row['buy_sell']
        else:
            if row['intoi_CE3']!=0:
                ratio=row['intoi_PE3']/row['intoi_CE3']
                if (ratio>=0.5 and ratio<=2):
                    return row['buy_sell']
        
        return ''
    

    def current_signal(row):
        if row['signal_shifted']>0.3 and row['signal_shifted']<3:
            if row['buy_sell']=='buy':
                difference=row['inth']-row['into']
                close_difference=row['intc']-row['into']
                if difference==0:
                    return 'sell'
                ratio=close_difference/difference
                if row['intc']<row['into']:
                    return 'sell'
                elif ratio<0.4 and ratio>0:
                    return 'sell'
                else:
                    return 'buy'
            else:
                difference=row['into']-row['intl']
                close_difference=row['into']-row['intc']
                if difference==0:
                    return 'buy'
                ratio=close_difference/difference
                
                if row['intc']>row['into']:
                    return 'buy'
                elif ratio<0.4 and ratio>0:
                    return 'buy'
                else:
                    return 'sell'
        else:
            return ''


            


    # def assign_signal_iv(row):
    #     if (row['iv_ce_change'] < 0 and row['iv_pe_change']>0) or  (abs(row['iv_ce_change'] - row['iv_pe_change'])>5 and abs(row['iv_ce_change'] <row['iv_pe_change'])):
    #         return 'Bearish'
    #     elif (row['iv_ce_change'] > 0 and row['iv_pe_change']<0) or (abs(row['iv_ce_change'] - row['iv_pe_change'])>5 and abs(row['iv_ce_change'] >row['iv_pe_change'])):
    #         return 'Bullish'
    #     else:
    #         return '--'
    

            
    # def assign_signal_iv_buy(row):
    #     if row['iv_ce_combined'] < row['iv_pe_combined']:
    #         return 'Bearish'
    #     else:
    #         return 'Bullish'



    def manipulate_data(final_data):
        final_data=pd.DataFrame(final_data)
        final_data['time_PE'] = pd.to_datetime(final_data['time_PE'], format='%d-%m-%Y %H:%M:%S')
        final_data['time_exp'] = (expiry_date - final_data['time_PE']).dt.total_seconds() / (365 * 24 * 60 * 60)
        final_data.to_csv('final_data.csv')
        final_data['CE_change_oi_perc']=final_data['intoi_CE']*1000/final_data['oi_CE'].shift(-1)
        final_data['PE_change_oi_perc']=final_data['intoi_PE']*1000/final_data['oi_PE'].shift(-1)
        final_data['combined_CE_oi_change']=final_data['intoi_CE']+final_data['intoi_CE2']
        final_data['combined_CE_total_oi']=final_data['oi_CE']+final_data['oi_CE2']
        
        final_data['combined_ce_volume']=final_data['intv_CE']+final_data['intv_CE2']
        final_data['combined_pe_volume']=final_data['intv_PE']+final_data['intv_PE2']

        final_data['combined_PE_oi_change']=final_data['intoi_PE']+final_data['intoi_PE2']
        final_data['combined_PE_total_oi']=final_data['oi_PE']+final_data['oi_PE2']
        final_data['single_difference']=abs(final_data['PE_change_oi_perc']-final_data['CE_change_oi_perc'])
        final_data['single_pcr']=final_data['intv_PE']/final_data['intv_CE']
        final_data['combined_CE_change_oi_perc']=final_data['combined_CE_oi_change']*1000/final_data['combined_CE_total_oi'].shift(-1)
        final_data['combined_PE_change_oi_perc']=final_data['combined_PE_oi_change']*1000/final_data['combined_PE_total_oi'].shift(-1)
        final_data['combined_difference']=abs(final_data['combined_CE_change_oi_perc']-final_data['combined_PE_change_oi_perc'])
        final_data['combined_pcr']=final_data['combined_pe_volume']/final_data['combined_ce_volume']
        final_data['combined_CE_change_oi_perc']=final_data['combined_CE_change_oi_perc'].round(2)
        final_data['combined_PE_change_oi_perc']=final_data['combined_PE_change_oi_perc'].round(2)
        final_data['CE_change_oi_perc']=final_data['CE_change_oi_perc'].round(2)
        final_data['PE_change_oi_perc']=final_data['PE_change_oi_perc'].round(2)
        final_data['single_difference']=final_data['single_difference'].round(0)
        final_data['combined_difference']=final_data['combined_difference'].round(0)
        final_data['combined_ce']=final_data['combined_CE_change_oi_perc']
        final_data['combined_pe']=final_data['combined_PE_change_oi_perc']
        final_data['cumulative_CE_change']=final_data['intvwap_CE']*final_data['intoi_CE']+final_data['intvwap_CE2']*final_data['intoi_CE2']
        final_data['cumulative_PE_change']=final_data['intvwap_PE']*final_data['intoi_PE']+final_data['intvwap_PE2']*final_data['intoi_PE2']

        final_data['cumulative_CE_total']=final_data['intvwap_CE']*final_data['oi_CE']+final_data['intvwap_CE2']*final_data['oi_CE2']
        final_data['cumulative_PE_total']=final_data['intvwap_PE']*final_data['oi_PE']+final_data['intvwap_PE2']*final_data['oi_PE2']

        final_data['cumulative_CE_perc']=final_data['cumulative_CE_change']*1000/final_data['cumulative_CE_total'].shift(-1)
        final_data['cumulative_PE_perc']=final_data['cumulative_CE_change']*1000/final_data['cumulative_PE_total'].shift(-1)

        final_data['cumulative_difference']=abs(final_data['cumulative_CE_perc']-final_data['cumulative_PE_perc'])
        final_data['cumulative_pcr']=final_data['cumulative_PE_total']/final_data['cumulative_CE_total']


        final_data['cumulative_CE_perc']=final_data['cumulative_CE_perc'].round(0)
        final_data['cumulative_PE_perc']=final_data['cumulative_PE_perc'].round(0)
        final_data['cumulative_difference']=final_data['cumulative_difference'].round(0)
        final_data['cumulative_pcr']=final_data['cumulative_pcr'].round(2)

        final_data['ce_oi']=final_data['intoi_CE']
        final_data['pe_oi']=final_data['intoi_PE']
        final_data['combined_ce_oi']=final_data['combined_CE_oi_change']
        final_data['combined_pe_oi']=final_data['combined_PE_oi_change']
        # final_data['Previous_5_Sum'] = final_data['combined_difference'].rolling(window=5).sum()
        final_data['Previous_5_Sum'] = final_data['combined_difference'].rolling(window=5, min_periods=1).mean()
        
        final_data['3_ce_oi']=final_data['combined_ce_oi']+final_data['intoi_CE3']
        final_data['3_pe_oi']=final_data['combined_pe_oi']+final_data['intoi_PE3']
        final_data['signal']=(final_data['3_pe_oi']/final_data['3_ce_oi']).round(2)
        
        # final_data['synthetic']=final_data['intc_CE']-final_data['intc_PE']-(final_data['ltp']-(final_data['higher_strike']+final_data['lower_strike'])/2)
        # greeks_data=get_option_greeks(final_data)
        # greeks_df=pd.DataFrame(greeks_data)

        # final_data['iv_ce']=greeks_df['iv_ce']
        # final_data['iv_ce2']=greeks_df['iv_ce2']
        # final_data['iv_ce3']=greeks_df['iv_ce3']
        # final_data['iv_pe']=greeks_df['iv_pe']
        # final_data['iv_pe2']=greeks_df['iv_pe2']
        # final_data['iv_pe3']=greeks_df['iv_pe3']
        # final_data['iv_ce4']=greeks_df['iv_ce4']
        # final_data['iv_pe4']=greeks_df['iv_pe4']

        # final_data['delta_ce']=greeks_df['delta_ce']
        # final_data['delta_ce2']=greeks_df['delta_ce2']
        # final_data['delta_ce3']=greeks_df['delta_ce3']
        # final_data['delta_pe']=greeks_df['delta_pe']
        # final_data['delta_pe2']=greeks_df['delta_pe2']
        # final_data['delta_pe3']=greeks_df['delta_pe3']
        # final_data['delta_ce4']=greeks_df['delta_ce4']
        # final_data['delta_pe4']=greeks_df['delta_pe4']

        # final_data['avg_5']=abs(final_data['inth'].shift(-1)-final_data['intl'].shift(-1))+abs(final_data['inth'].shift(-2)-final_data['intl'].shift(-2))+abs(final_data['inth'].shift(-3)-final_data['intl'].shift(-3))+abs(final_data['inth'].shift(-4)-final_data['intl'].shift(-4))+abs(final_data['inth'].shift(-5)-final_data['intl'].shift(-5))
        # final_data['OI_signal'] = final_data.apply(assign_signal_oi, axis=1)
        # final_data['OI_signal_combined']=final_data.apply(assign_signal_oi_combined,axis=1)
        final_data['Position']=final_data.apply(new_position,axis=1)
        # final_data['ltp_diff']=final_data['ltp']-final_data['ltp'].shift(-1)
        # final_data['option_diff']=final_data['intc_CE']-final_data['intc_CE'].shift(-1)-(final_data['intc_PE']-final_data['intc_PE'].shift(-1))
        final_data['buy_sell']=final_data.apply(buy_sell_signal,axis=1)


        final_data['signal_shifted'] = final_data['signal'].shift(-1) 
        final_data['current']=final_data.apply(current_signal,axis=1)
        final_data['operator']=final_data.apply(get_operator_signal,axis=1)
        # final_data['IV_signal'] = final_data.apply(assign_signal_iv, axis=1)
        final_data['total_delta_ce']=round((abs(final_data['delta_ce'])*final_data['intoi_CE'] + abs(final_data['delta_ce2'])*final_data['intoi_CE2'] + abs(final_data['delta_ce3'])*final_data['intoi_CE3'] + abs(final_data['delta_ce4'])*final_data['intoi_CE4']),0)
        final_data['total_delta_pe']=round((abs(final_data['delta_pe'])*final_data['intoi_PE'] + abs(final_data['delta_pe2'])*final_data['intoi_PE2'] + abs(final_data['delta_pe3'])*final_data['intoi_PE3'] + abs(final_data['delta_pe4'])*final_data['intoi_PE4']),0)
        final_data['delta_ratio']=round(final_data['total_delta_pe']/final_data['total_delta_ce'],2)
        final_data.to_csv("final_data.csv")
        # resultant_data=final_data[['ltp','time_CE','combined_ce','combined_pe','combined_difference','combined_pcr','volatility_ce','volatility_pe','OI_signal']]
        resultant_data=final_data[['ltp','time_CE','buy_sell','intoi_CE3','intoi_PE3','3_ce_oi','3_pe_oi','signal','Position']]
        return resultant_data

    resultant_data=manipulate_data(final_data)

    return resultant_data




