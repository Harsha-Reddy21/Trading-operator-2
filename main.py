import requests
import numpy as np
import faiss
import pickle

from add_index import embeddings_5,index_5
from get_vector_embeddings import vector_embedding
total_length=len(embeddings_5)




def get_indices(df_5,k):
    final_result_data={}

    query_vector_5=vector_embedding(df_5,5,k)
    distances_5, indices_5= index_5.search(np.array([query_vector_5]), total_length)
    normalized_distances_5 = (distances_5 - np.min(distances_5)) / (np.max(distances_5) - np.min(distances_5))
    normalized_distances_5=normalized_distances_5[0].tolist()
    indices_5=indices_5[0].tolist()
    for i in range(len(indices_5)):
        final_result_data[indices_5[i]]=(1-normalized_distances_5[i])



    final_indices = sorted(final_result_data, key=lambda x: final_result_data[x],reverse=True)
    final_indices=final_indices[:50]
    sorted_dict = {key: final_result_data[key] for key in final_indices}
    final_data_2=sorted_dict


    return final_indices,final_data_2