import requests
import my_secrets
import csv
from datetime import datetime

from collections import defaultdict
from pprint import pprint
import json

from collections import Counter



#url = "https://certificationapi.oshwa.org/api/projects?limit=1000"

#signin stuff 
authorization_string = 'Bearer ' + my_secrets.oshwa_api_token
payload = {}
headers = {
    'Content-Type': 'application/json',
    'Authorization': authorization_string
}




####get the total number of projects so you can loop correctly 
#API url 
url = 'https://certificationapi.oshwa.org/api/projects' 
#get the data
response = requests.request("GET", url, headers=headers, data=payload)
#parse the data
json_data = response.json()
#this is the total number of projects
total_number_of_certified_hardware = json_data['total']


#initial variables for getting all of the data
api_download_limit = 1000
api_offset = 0

#to hold all of the data 
all_data = []


#function to get the api data and add it to a dict
def get_data_chunk(limit, offset): 
    #url to be constructed, including the limit (total number of responses) and offset arguments 
    url = 'https://certificationapi.oshwa.org/api/projects?limit=' + str(limit) + '&offset=' + str(offset) 
    #get the data
    response = requests.request("GET", url, headers=headers, data=payload)

    #parse the data
    json_data = response.json()
    #print(json_data)

    #append the data to the all_data dictionary
    for i in json_data['items']:
        all_data.append(i)

    
    #increment the offset
    global api_offset 
    api_offset += 1000

#fill up the list with all of the entires
# while the offset is less than the total number of hardware entries    
while api_offset < total_number_of_certified_hardware:
    #get it
    get_data_chunk(api_download_limit, api_offset)
    # print(api_offset)

#modifying the standard data dump
for i in all_data:
    ####adding date key/values
    try:
        #pull out the date
        certificationDate = i['certificationDate']
    except:    
        print("error with " + i['oshwaUid']) 
    #turn it into a datetime object
    dt = datetime.fromisoformat(certificationDate)
    #create a new year key/value pair
    i['certYear'] = dt.year 
    #create a new month key/value pair
    i['certMonth'] = dt.month

    #remove the project description (if it exists) because special characters were screwing up some of the csv outputs
    if 'projectDescription' in i.keys():
        i.pop('projectDescription')

#get all of the keys (just look at the first entry in the list because they are all the same)
fieldnames = list(all_data[0].keys())
#this key happens not to be in the first entry
if 'previousVersions' not in fieldnames:
    print('adding previousVersions key')
    fieldnames.append('previousVersions')


# with open('output/full_api_data_dump.csv', 'w') as csv_file:
#     #imports the fieldnames from above
#     writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
#     #writes the header row based on the fieldnames 
#     writer.writeheader()
#     #writes one row per institution blob
#     writer.writerows(all_data)    

#print(all_data)

cern_users = []

for i in all_data:
    #just to narrow down the pool during testing
    if i['certYear'] == 2025:
        # if CERN is in any of the license names
        if 'CERN' in (i['hardwareLicense'] or i['softwareLicense'] or i['documentationLicense']):
            #create an entry-specific dictionary
            short_dict = {'oshwaUid':i['oshwaUid'], 'hardwareLicense':i['hardwareLicense'], 'softwareLicense':i['softwareLicense'], 'documentationLicense':i['documentationLicense']} 
            #add it to cern_users
            cern_users.append(short_dict)
#print(cern_users)

#cern used in hw
cern_hw = 0
#cern used in sw
cern_sw = 0
#cern used in doc
cern_doc = 0
#cern used in all three
cern_trifecta = 0
#cern used in hw + doc, and sw is "no software"
cern_hw_doc_no_sw = 0
#project uses the same cern for all ('no software' does not preclude a match)
identical_cern = 0
#total number of projects with any cern
cern_total = 0

cern_trifecta_list = []
identical_cern_list = []

cern_ohl_s_other_licenses_software = {}
cern_ohl_s_other_licenses_documentation = {}
cern_ohl_w_other_licenses_software = {}
cern_ohl_w_other_licenses_documentation = {}
cern_ohl_p_other_licenses_software = {}
cern_ohl_p_other_licenses_documentation = {}

# #if the hardware license is P
# if i['hardwareLicense'] == 'CERN-OHL-P-2.0':
#     #if the software license is not P
#     if i['softwareLicense'] != 'CERN-OHL-P-2.0':
#         #if the license is already in the dictionary
#         if i['softwareLicense'] in cern_ohl_p_other_licenses_software:
#             #increase the count by one
#             cern_ohl_p_other_licenses_software[i['softwareLicense']] += 1
#         else:
#             #add it to the dictionary
#             cern_ohl_p_other_licenses_software[i['softwareLicense']] = 1
###^^^this is the model for the other_license_dictionary_filler function 
###used to create all of the other other license dictionaries
def other_license_dictionary_filler(license_category, license, target_dict):
    if i['hardwareLicense'] == license:
        #if the software license is not P
        if i[license_category] != license:
            #if the license is already in the dictionary
            if i[license_category] in target_dict:
                #increase the count by one
                target_dict[i[license_category]] += 1
            else:
                #add it to the dictionary
                target_dict[i[license_category]] = 1

for i in cern_users:
    cern_total+=1
    ####basic analysis section
    if 'CERN' in i['hardwareLicense']:
        cern_hw+=1
    if 'CERN' in i['softwareLicense']:
        cern_sw+=1
    if 'CERN' in i['documentationLicense']:
        cern_doc+=1
    #a cleaner way of writing if 'CERN' in i['hardwareLicense'] and 'CERN' in i['softwareLicense'] and 'CERN' in i['documentationLicense']:
    #both of these are CERN trifecta
    if all('CERN' in i[key] for key in ['hardwareLicense', 'softwareLicense', 'documentationLicense']):
        cern_trifecta += 1
        cern_trifecta_list.append(i)
    if 'CERN' in i['hardwareLicense'] and 'No software' in i['softwareLicense'] and 'CERN' in i['documentationLicense']:
        cern_hw_doc_no_sw+=1
        cern_trifecta_list.append(i)
    
    ####more complex analysis section 
    #does the project use the same cern license for all elements (No software does not break this)
    if ('CERN' in i['hardwareLicense'] and 
    i['hardwareLicense'] == i['documentationLicense'] and 
    (i['softwareLicense'] == i['hardwareLicense'] or i['softwareLicense'] == 'No software')):
        identical_cern+=1
        identical_cern_list.append(i)
    
    # #if the hardware license is P
    # if i['hardwareLicense'] == 'CERN-OHL-P-2.0':
    #     #if the software license is not P
    #     if i['softwareLicense'] != 'CERN-OHL-P-2.0':
    #         #if the license is already in the dictionary
    #         if i['softwareLicense'] in cern_ohl_p_other_licenses_software:
    #             #increase the count by one
    #             cern_ohl_p_other_licenses_software[i['softwareLicense']] += 1
    #         else:
    #             #add it to the dictionary
    #             cern_ohl_p_other_licenses_software[i['softwareLicense']] = 1
    other_license_dictionary_filler('softwareLicense', 'CERN-OHL-S-2.0', cern_ohl_s_other_licenses_software)
    other_license_dictionary_filler('documentationLicense', 'CERN-OHL-S-2.0', cern_ohl_s_other_licenses_documentation)
    other_license_dictionary_filler('softwareLicense', 'CERN-OHL-W-2.0', cern_ohl_w_other_licenses_software)
    other_license_dictionary_filler('documentationLicense', 'CERN-OHL-W-2.0', cern_ohl_w_other_licenses_documentation)
    other_license_dictionary_filler('softwareLicense', 'CERN-OHL-P-2.0', cern_ohl_p_other_licenses_software)
    other_license_dictionary_filler('documentationLicense', 'CERN-OHL-P-2.0', cern_ohl_p_other_licenses_documentation)




    
    


#identifies the cern trifecta entries that don't use the same cern license
uneven_cern_list = cern_trifecta_list
for i in identical_cern_list:
    if i in uneven_cern_list:
        uneven_cern_list.remove(i)






print(f'cern_hw = {cern_hw}')
print(f'cern_sw = {cern_sw}')
print(f'cern_doc = {cern_doc}')
print(f'cern_trifecta = {cern_trifecta}')
print(f'cern_hw_doc_no_sw = {cern_hw_doc_no_sw}')
print(f'identical_cern = {identical_cern}')
print(f'cern_total = {cern_total}')

print('')
print(f'{cern_total} projects use a CERN license \n')
print(f'{cern_hw} of the {cern_total} projects that use CERN licenses use it as their hardware option. \n')
print(f'{cern_trifecta + cern_hw_doc_no_sw} projects ({int(((cern_trifecta + cern_hw_doc_no_sw)/cern_total)*100)}%) that use CERN to license anything use it to license everything that is licensable. That includes {cern_trifecta} projects that use CERN in all three categories, and an additional {cern_hw_doc_no_sw} projects that use CERN for hardware and documentation while indicating that there is no software involved in the project.  \n')
print(f'Of the {cern_trifecta + cern_hw_doc_no_sw} that use CERN to license everything that is licensable, {identical_cern} use the same license for all licensable elements \n')
#print(f'cern_trifecta_list: {cern_trifecta_list}')
#print(f'identical_cern_list: {identical_cern_list}')
print(f'if it exists, here is the cern trifecta entry that does not use a uniform license: {uneven_cern_list}')

print('')
print('')
print(f'software licenses for cern-S: {cern_ohl_s_other_licenses_software}')
print('')
print(f'hardware licenses for cern-S: {cern_ohl_s_other_licenses_documentation}')
print('')
print(f'software licenses for cern-W: {cern_ohl_w_other_licenses_software}')
print('')
print(f'hardware licenses for cern-W: {cern_ohl_w_other_licenses_documentation}')
print('')
print(f'software licenses for cern-P: {cern_ohl_p_other_licenses_software}')
print('')
print(f'hardware licenses for cern-P: {cern_ohl_p_other_licenses_documentation}')