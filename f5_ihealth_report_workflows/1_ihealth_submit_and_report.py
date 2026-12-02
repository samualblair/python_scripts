# Created by: Michael Johnson - 10-15-2025
# Scripts to upload QKview file(s) to iHealth, pull information for iHealth and customize report data

# /// script
# requires-python = ">=3.15"
# dependencies = [
#     "requests>=2.34.2",
# ]
# ///

# import required modules
import json
import os
import sys
import time
import xml.etree.ElementTree as ET

import requests

# TODO: Parse Report for H770025 (orphaned objects) and H770025-1 (unused certs)

def parse_json_unused_objects_report(ihealth_diagnostic_dictionary:dict) -> dict:
    """
    Takes in obtains diagnostics data JSON in dictionary format and returns as a dictionary.
    Parses iHealth Report for H770025 (orphaned objects) and H770025-1 (unused certs and ssl-profiles)
    """

    new_dict = {}

    for x in ihealth_diagnostic_dictionary['diagnostics']['diagnostic']:

        # Key in on unused objects
        if x['name'] == "H770025":
            for unused_item in x['output']:
                if unused_item[0:14] == "Unused pools: ":
                    length_unused_item = len(unused_item)
                    # Split list, and strip leading whitespace
                    new_dict['unused_pools'] = [part.strip() for part in unused_item[14:length_unused_item-1].split(",")]
                if unused_item[0:15] == "Unused irules: ":
                    length_unused_item = len(unused_item)
                    # Split list, and strip leading whitespace
                    new_dict['unused_irules'] = [part.strip() for part in unused_item[15:length_unused_item-1].split(",")]
                if unused_item[0:14] == "Unused nodes: ":
                    length_unused_item = len(unused_item)
                    # Split list, and strip leading whitespace
                    new_dict['unused_nodes'] = [part.strip() for part in unused_item[14:length_unused_item-1].split(",")]
                if unused_item[0:18] == "Unused snatpools: ":
                    length_unused_item = len(unused_item)
                    # Split list, and strip leading whitespace
                    new_dict['unused_snatpools'] = [part.strip() for part in unused_item[18:length_unused_item-1].split(",")]
                if unused_item[0:17] == "Unused monitors: ":
                    length_unused_item = len(unused_item)
                    # Split list, and strip leading whitespace
                    new_dict['unused_monitors'] = [part.strip() for part in unused_item[17:length_unused_item-1].split(",")]

        # Key in on unused objects
        if x['name'] == "H770025-1":
            for unused_item in x['output']:
                # Key in on not used by Virtual Server
                if unused_item[0:77] == "The following SSL certificates are not currently in use by a virtual server: ":
                    length_unused_item = len(unused_item)
                    # Split list based on {,}, and strip leading whitespace { }
                    temp_list = [part.strip() for part in unused_item[77:].split(",")]
                    # also need to handle extra {'} braces
                    temp_list2 = [part.strip('\'') for part in temp_list]
                    # finally remove case of {and '}
                    temp_list3 = [part.strip('and \'') for part in temp_list2]
                    new_dict['unused_certs'] = temp_list3

                # Key in on Certs used by Profiles but Profiles not in use
                if unused_item[0:19] == "\n      Certificate ":
                    length_unused_item = len(unused_item)
                    temp_list = [part.strip() for part in unused_item.split("\n")]

                    # Strip out empty list items using list comprehension
                    new_dict['unused_cert_profiles'] = [x for x in temp_list if x.strip()]

                # TODO: Add build dictionary entires for each cert profile that is not attached to a virtual server, that is used by profiles
                # Probably Key in Cert name, list of profiles
    # TODO:
    # Create tmsh removal commands script based on report

    return(new_dict)


def f5_ihealth_api_get_diagnostics_json(f5_ihealth_token:str, f5_ihealth_qkview_id:str, ca_cert:str) -> dict:
    """
    Logs into ihealth api , obtains diagnostics data in JSON format and returns as a dictionary
    """

    url = f"https://ihealth-api.f5.com/qkview-analyzer/api/qkviews/{f5_ihealth_qkview_id}/diagnostics.json?set=hit"

    headers = {
        'Accept': 'application/vnd.f5.ihealth.api',
        'Authorization': f'Bearer {f5_ihealth_token}'
    }

    # Catches Certificate Error and close more gracefully
    try: 
        response = requests.request("GET", url, headers=headers, verify=ca_cert)
    except requests.exceptions.SSLError as err_message :
        print(f'SSL Error During Report Pull Attempt - Reason: {err_message}\n')
        sys.exit()
    except requests.exceptions.RequestException as err_message:
        print(f'Other RequestException: {err_message}')
        sys.exit()

    # TODO: Add option to bypass CA validation if required
    # response = requests.request("GET", url, headers=headers)

    if response.status_code == 401:
        print(f"Unauthorized - Report ID:{f5_ihealth_qkview_id} Code: {response.status_code}")
        return("RESPONSE_401")
    elif response.status_code == 404:
        print(f"Unable to pull iHealth Report - Report ID:{f5_ihealth_qkview_id} Code: {response.status_code}")
        return("RESPONSE_404")
    elif response.status_code == 202:
        print(f"Unable to pull iHealth Report Yet - Still Processing - Report ID:{f5_ihealth_qkview_id} Code: {response.status_code}")
        return("RESPONSE_202")
    else:
        print(f"The GET diagnostics response - Report ID:{f5_ihealth_qkview_id} Code: {response.status_code}")
        # print(response.text)

    # To load response as object
    # json_dict = response.json
    # Then to print back as formatted string
    # json_string = json.dumps(json_dict, indent=4)
    return(response.json())


def f5_ihealth_api_login(f5_ihealth_user:str, f5_ihealth_pass:str, ca_cert:str) -> str:
    """
    Logs into ihealth api and returns token
    """

    # # Setup Session to include Basic Auth
    # session = requests.Session()
    # session.auth = (f5_ihealth_user, f5_ihealth_pass)

    # Random value? Account number? 
    # Seems to be a Static ID for the iHealth Open Auth 2 ID - ausp95ykc80HOU7SQ357
    # See https://clouddocs.f5.com/api/ihealth/Authentication.html
    ihealth_oauth2_app_id = "ausp95ykc80HOU7SQ357"

    url = f"https://identity.account.f5.com/oauth2/{ihealth_oauth2_app_id}/v1/token"
    payload = 'grant_type=client_credentials&scope=ihealth'

    headers = {
        'Accept': 'application/json',
        'Content-Type': 'application/x-www-form-urlencoded'
    }

    # Catch Certificate Error and close more gracefully - but POST seems to never error even on invalid cert CA
    # May be that POST uses urllib3 and built-in ca trust
    try:
        response = requests.request(
            "POST", url, headers=headers, data=payload, verify=ca_cert, auth=(f5_ihealth_user, f5_ihealth_pass))
    except requests.exceptions.SSLError as err_message :
        print(f'SSL Error During Login Attempt - Reason: {err_message}\n')
        sys.exit()
    except requests.exceptions.RequestException as err_message:
        print(f'Other RequestException: {err_message}')
        sys.exit()


    # TODO: Add option to bypass CA validation if required
    # response = requests.request(
    #     "POST", url, headers=headers, data=payload, auth=(f5_ihealth_user, f5_ihealth_pass))

    # TODO: Add More Custom logic for highlighting expected errors or API rate limiting
    # if response.status_code == 429:
    #     print(f"Hitting Rate Limits due to response code was: {response.status_code}")
    #     print("Waiting 10 sec...")
    #     time.sleep(10)
    #     print("Continuing...and Trying Again")
    #     response = requests.request(
    #         "POST", url, headers=headers, data=payload, verify=ca_cert)
    # if response.status_code == 409:
    #     print(f"The Object Probably Already Existed - The response code was: {response.status_code}")
    if response.status_code == 401:
        print(f"Unauthorized - Login Failed: {response.status_code}")
        return("LOGIN_401")
    else:    
        print(f"The API Login response code was: {response.status_code}")

    # print(response.text)
    response_json = response.json()
    access_token = response_json["access_token"]

    # Arbitrary 1 second wait to ensure access token is in effect prior to other API calls
    time.sleep(1)

    return(access_token)


def upload_qkview_to_ihealth(f5_ihealth_token:str, qkview_file:str, qkview_file_name:str, ca_cert:str):
    """
    Uploads a QKview file to iHealth
    """

    print('Uploading to ihealth: ' + qkview_file)
    # ihealth_visible_in_gui = ''
    # ihealth_description = ''
    # ihealth_f5_support_case = ''
    # ihealth_share_with_case_owner = ''
    

    url = 'https://ihealth2-api.f5.com/qkview-analyzer/api/qkviews'
    payload = {
        'visible_in_gui': 'True',
        'description': 'api sending of qkview',
        'f5_support_case': '',
        'share_with_case_owner': ''
    }
    with open(qkview_file,'rb') as qkview_file_data :
        files = {
            'qkview': (qkview_file_name, qkview_file_data,'application/octet-stream') 
        }
        headers = {
            'Accept': 'application/vnd.f5.ihealth.api',
            'Authorization': f'Bearer {f5_ihealth_token}'
        }

        # Catch Certificate Error and close more gracefully - but POST seems to never error even on invalid cert CA
        # May be that POST uses urllib3 and built-in ca trust
        try:
            response = requests.request(
                "POST", url, headers=headers, data=payload, files=files, verify=ca_cert)
        except requests.exceptions.SSLError as err_message :
            print(f'SSL Error During Upload Attempt - Reason: {err_message}\n')
            sys.exit()
        except requests.exceptions.RequestException as err_message:
            print(f'Other RequestException: {err_message}')
            sys.exit()

    # TODO: Add option to bypass CA validation if required
    # response = requests.request(
    #     "POST", url, headers=headers, data=payload, files=files)

    print(f"The QKview upload response code was: {response.status_code}")

    # Need to work on response
    # print(response.text)
    #response_json = response.json()
    #access_upload_results = response_json["access_token"]
    access_upload_results = response.text

    # TODO: Work on collecting results id list by parsing xml
    # Looks like response can come in xml
    # qkview.gui_uri

    access_upload_results_parsed = parse_qkview_xml(access_upload_results)


    # Arbitrary 1 second wait to no try and upload to fast
    time.sleep(1)

    return(access_upload_results_parsed)


def upload_directory_files_to_ihealth(token, directory:str, ca_cert:str):
    """
    Recursively finds QKview files and uploads to iHealth
    """

    upload_results = { }
    # iterate over files in
    # that directory
    # Walk directory tree and record for later use
    recursive_folder_list = []    
    for currentpath, folders, files in os.walk(directory):
        for folder in folders:
            # print(os.path.join(currentpath, file))
            recursive_folder_list.append(os.path.join(currentpath, folder))
    # Also add base folder to list
    recursive_folder_list.append(directory)

    # print(sys.argv[1])
    try:
        for folder_name in recursive_folder_list:
            for file_name in os.listdir(folder_name):
                file_contents = os.path.join(folder_name, file_name)
                # checking if it is a file
                if os.path.isfile(file_contents):
                    try:
                        # Only try to parse file if it is name ends with .json
                        if file_name[-7:] == ".qkview":
                            upload_results[file_contents] = upload_qkview_to_ihealth(token, file_contents, file_name, ca_cert)
                    # Catch when file is not parsable UTF 8 or similar
                    except UnicodeDecodeError:
                        print('Fail to read file - ' + file_name + ' : Is this a file to be read?')
    except IndexError:
        print('Issue with file - ' + file_name)
    except FileNotFoundError:
        print('ERROR - File or Folder was not found - are you sure this is the correct path? \n' + folder_name)
        sys.exit()

    return(upload_results)

def parse_qkview_xml(xml_var):
    """
    ParsesXML data from ihealth qkview upload.
    Returns dict with: ihealth_id, gui_uri, diagnostics, commands, bigip
    """

    # Option 1a
    # # create element tree object from File
    # tree = ET.parse(xml_var)

    # Option 2a
    # # Create element tree object from string
    # tree = ET.ElementTree(ET.fromstring(xml_var))

    # Option 1b and 2b
    # # get root element
    # root = tree.getroot()

    # Option 3
    # Create root from string directly
    root = ET.fromstring(xml_var)

    # holding dict
    qkview_info = {}

    # iterate items
    for item in root.findall('./'):

        # print(item.tag)
        if item.tag == 'gui_uri':
            qkview_info[item.tag] = item.text.encode('utf8')
        if item.tag == 'diagnostics':
            qkview_info[item.tag] = item.text.encode('utf8')
        if item.tag == 'files':
            qkview_info[item.tag] = item.text.encode('utf8')
        if item.tag == 'commands':
            qkview_info[item.tag] = item.text.encode('utf8')
        if item.tag == 'bigip':
            qkview_info[item.tag] = item.text.encode('utf8')
    
    qkview_info['ihealth_id'] = qkview_info['gui_uri'][42:]

    # return xml items
    return qkview_info



if __name__ == "__main__":

    load_settings_parameters = input('Do you want to load parameters from json file f5_ihealth_parameters.json (Please enter: yes , no)\n')
    load_parameters_question_count = 0
    while load_parameters_question_count < 3:
        if load_settings_parameters == "yes" or load_settings_parameters == "no":
            load_parameters_question_count = 3
        else:
            if load_parameters_question_count < 2:
                print("Invalid answer, please enter exactly: yes , no")
                load_settings_parameters = input('Do you want to load parameters from json file f5_ihealth_parameters.json (Please enter: yes , no)\n')
            elif load_parameters_question_count == 2:
                print("Still Invalid answer, Proceeding to not load settings")
                load_settings_parameters = "no"
            load_parameters_question_count += 1

    # Proceed obtain password and load all other parameters
    if load_settings_parameters == "yes":

        load_dic = {}
        filename_string = './f5_ihealth_parameters.json'
        with open(filename_string, 'r') as input_file:
            load_dic = json.load(input_file)

        # ihealth_operation_chosen = load_dic['ihealth_operation_chosen']
        base_directory = load_dic['base_directory']
        user = load_dic['user']
        server_cert_ca_location = load_dic['server_cert_ca_location']
        print('Loaded Parameters from json :')
        # print('ihealth_operation_chosen = ' + str(ihealth_operation_chosen))
        print('base_directory = ' + str(base_directory))
        print('user = ' + str(user))
        print('server_cert_ca_location = ' + str(server_cert_ca_location))
        password = input('Please enter iHealth API Password - This should be API Specific not normal Web Password \n')
        ihealth_operation_chosen = input('Please Chose your selection - Submit QKview to iHealth or Obtain report ( all , 1_submit , 2_report ) \n')


    # Proceed to obtain all parameters
    elif load_settings_parameters == "no":
        ihealth_operation_chosen = input('Please enter your selection - Submit QKview to iHealth or Obtain report ( all , 1_submit , 2_report ) \n')

        # Assign base directory - For parsing QkView Files and storing reports
        base_directory = input('Please enter folder name to parse QKview files recursively and/or Store Reports in (HINT: may navigate back a folder with ../FOLDERNAME )\n')

        # USER CAN BE CREATED at https://account.f5.com/ihealth2 or https://account.f5.com/ihealth
        # Navigating to the settings page, and generating a Client ID and Client Secret by clicking the relevant button.

        user = input('Please enter iHealth API Username - This should be API Specific not normal Web Username \n')
        password = input('Please enter iHealth API Password - This should be API Specific not normal Web Password \n')
        server_cert_ca_location = input('Please enter CA location for iHealth\n')

    # Initial Login
    login_token = f5_ihealth_api_login(user, password, server_cert_ca_location)
    if login_token == ("LOGIN_401"):
        sys.exit("API Login Failed - Ending Script, Please validate credentials and try again")

    save_settings_parameters = "yes"
    if save_settings_parameters == "yes":
        # Save non-secure (not password) parameters to file for easy re-use
        f5_ihealth_parameters = {}
        f5_ihealth_parameters["ihealth_operation_chosen"] = ihealth_operation_chosen
        f5_ihealth_parameters["base_directory"] = base_directory
        f5_ihealth_parameters["user"] = user
        f5_ihealth_parameters["server_cert_ca_location"] = server_cert_ca_location

        f5_ihealth_parameters_json_string = json.dumps(f5_ihealth_parameters, indent=4)
        filename_string = './f5_ihealth_parameters.json'
        with open(filename_string, 'w') as output_file:
            output_file.write(f5_ihealth_parameters_json_string)


    # Submit Report if chosen
    if (ihealth_operation_chosen == "1_submit") or (ihealth_operation_chosen == "all"):
        results_dict = upload_directory_files_to_ihealth(login_token, base_directory, server_cert_ca_location)
        # Save Results ID List results id list
        f5_ihealth_qkview_id_list = [ ]
        for qkview_report in results_dict:
            # Convert to binary string to ascii string first
            binary_string_id_value = results_dict[qkview_report]['ihealth_id']
            id_value = binary_string_id_value.decode('ascii')
            f5_ihealth_qkview_id_list.append(id_value)
        filename_string = './qkview_id_list.json'
        f5_ihealth_qkview_id_data_json_string = json.dumps(f5_ihealth_qkview_id_list, indent=4)
        with open(filename_string, 'w') as output_file:
            output_file.write(f5_ihealth_qkview_id_data_json_string)

        # Catch when submitting and processing - wait for processing and re-login after waiting
        if ihealth_operation_chosen == "all":
            print('Sleeping for 30 minutes prior to attempting to retrieve results - they need time to process')
            time.sleep(1800)
            # Update Login after 30min sleep
            login_token = f5_ihealth_api_login(user, password, server_cert_ca_location)
            if login_token == ("LOGIN_401"):
                sys.exit("API Login Failed - Ending Script, Please validate credentials and try again")

    else:

        # Try to Load List from existing file
        try:
            # Example list
            # f5_ihealth_qkview_id_list = [ "26218976", "26218972"]
            f5_ihealth_qkview_id_list = [ ]
            filename_string = './qkview_id_list.json'
            with open(filename_string, 'r') as input_file:
                qkview_id_list = json.load(input_file)
                for item_in_list in qkview_id_list:
                    f5_ihealth_qkview_id_list.append(item_in_list)
        except FileNotFoundError:
            print('Fail to read file - ' + filename_string + ' : Was there a qkview_id_list.json present in your working directory?')


    # Download Report if chosen
    if (ihealth_operation_chosen == "2_report") or (ihealth_operation_chosen == "all"):

        # TODO: Build in 401 login error catch, and login again if required at least 1 retry or based on login token time tracking

        # Check if f5_ihealth_qkview_id_list is defined
        if not (f5_ihealth_qkview_id_list):
            print('Unable to collect report - No QKview ID list available')
        else:
            for f5_ihealth_qkview_id in f5_ihealth_qkview_id_list:
                ihealth_diagnostic_data_dict = f5_ihealth_api_get_diagnostics_json(login_token, f5_ihealth_qkview_id, server_cert_ca_location)
                if ihealth_diagnostic_data_dict == ("RESPONSE_404") or ihealth_diagnostic_data_dict == ("RESPONSE_202"):
                    # Catch 404 if unable to fine report id but don't stop processing other report ids
                    # Catch 202 if unable to process yet on report id but don't stop processing other report ids
                    pass
                elif ihealth_diagnostic_data_dict == ("RESPONSE_401"):
                    # Catch if unable to log into API - end processing of all
                    sys.exit("API Unauthorized - Possible Login Has Expired - Ending Script, Please validate credentials and try again")
                else:
                    filename_string = f'./{ihealth_diagnostic_data_dict["system_information"]["hostname"]}_diag_data.json'
                    # No need to parse out - backup entire response
                    ihealth_diagnostic_data_json_string = json.dumps(ihealth_diagnostic_data_dict, indent=4)
                    with open(filename_string, 'w') as output_file:
                        output_file.write(ihealth_diagnostic_data_json_string)

                    try:
                        unused_object_data_dict = parse_json_unused_objects_report(ihealth_diagnostic_data_dict)
                        filename2_string = f'./{ihealth_diagnostic_data_dict["system_information"]["hostname"]}_diag_unused.json'
                        # No need to parse out - backup entire response
                        unused_object_data_dict_string = json.dumps(unused_object_data_dict, indent=4)
                        with open(filename2_string, 'w') as output_file:
                            output_file.write(unused_object_data_dict_string)
                    except KeyError:
                        print("Error pulling unused objects report")
                    except LookupError:
                        print("Error pulling unused objects report")
