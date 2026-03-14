#entorno\scripts\activate - deactivate
#Notes:
 #It must report if some specific Video Id has become "Deleted" or disappeared and what title it used to be
 #implement an option to print the entire play list
 


from googleapiclient.discovery import build
import os
import time
import json # for testing
import csv

id_title = {}
match = False
miss = {}
test=0

#Extracting playlist to store it in a dictionary var
def extract():
    #initializing vars
    c=0
    next_p=None
    key = 'AIzaSyD6YYI-67gvTInOPoFvqJdxXN3D2HSwBWo'
    yt=build('youtube','v3',developerKey=key)

    #extraction request
    print('\nExtracting playlist..')
    while True:
        request=yt.playlistItems().list(part='snippet', 
            pageToken=next_p,
            maxResults=50, 
            playlistId='PLcigMaOVVhLMpU-GGZUGQ8E3lEKs2hIhb')
                                                                        
        res = request.execute()

        for item in res['items']:
            c=c+1
            id_title[item['snippet']['resourceId']['videoId']] = item['snippet']['title'] #store video id as a dictoinary key and video title as the value
            #print(json.dumps(item['snippet']['resourceId']['videoId'], indent=2)) # to navigate the object for testing
            #print('Id:', item['snippet']['resourceId']['videoId'], '- Title:',item['snippet']['title'], '- '+str(c))
        
        next_p = res.get('nextPageToken')

        if not next_p:
            break
        #print(res)

#Saving current playlist for the next checking or saving a backup of the old playlist depending the on the case
def save(backup=False): #if backup = True as a parameter we will save a copy of save2.csv before it's overwritten by temp2.csv
    tmp = 'temp2.csv'
    folder ='save2.csv'
    
    #If backup == True the goal is just use the functions to duplicate save2.csv content inside backup folder under a new name
    if backup == True:
         tmp = 'save2.csv'
         name = input('Name file: ')
         folder = 'backup\\'+name+'.csv'
    
    #opening temp2.csv file to save it in a dict (when by default)
    with open(tmp, 'r', newline='', encoding = 'utf-16') as temp: #to handle csv files newline='' is required 
        read_file = csv.reader(temp)
        temp_data = dict(read_file)

        #copying temp2.csv into save2.csv to save the current playlist for the next comparison (when by default) 
        save = open(folder, 'w', newline='', encoding = 'utf-16') # just anoter method to open a file instead of using with
        copy = csv.writer(save)
        for key, value in temp_data.items():
            copy.writerow([key, value])
        save.close() #when a file is opened without using "with" statement you need to use the "close()" method
         
#Writing extracted playlist to temp.csv file        
def temp():  
    with open('temp2.csv', 'w', newline='', encoding='utf-16') as temp:
        file = csv.writer(temp)
        for key, value in id_title.items():
            file.writerow([key, value])

    #figuring out if save exist and has content
    if os.path.exists('save2.csv'):
        print('file exists')
    else: 
        print("Creating save2.csv file")
        save()

    
#comparison process
def process():
    global match
    
    #open saved playlist (previous temp.csv) to push it into a dictionary
    with open("save2.csv", 'r', newline='', encoding='utf-16') as saved:
        read_saved = csv.reader(saved)
        saved_dict = dict(read_saved)

        #open current playlist (current temp2.csv) to push it into dictionary
        current = open('temp2.csv', 'r', newline='', encoding='utf-16')
        read_current = csv.reader(current)
        current_dict = dict(read_current)

        #do the comparison where
        for sav_id, sav_title in saved_dict.items():
            for cur_id, cur_title in current_dict.items():
                #print('saved:',sav_id,sav_title,'current:',cur_id,cur_title)
                
                #Titles match (dict values): if titles match, all right, nothing to report
                if sav_title == cur_title: # remvove and test == 1:
                    match = True
                    break 
                #IDs match (dict keys): it's not necessarily ok. Something is odd. Why the title didn't match?    
                elif sav_id == cur_id:
                    match = True
                    miss[sav_id] = [sav_title, cur_title]

            #if match remains false after finishing the inner loop that means that item saved_dict was never found in current_dict        
            if match == True:
                match = False
            else:
                miss[sav_id] = [sav_title,'lost']
            # 
#--X--: Test the function process by removing songs from temp file and create the lost() function to write the miss dict but in .txt format        

#Saving casualties
def lost():
	if miss == {}:
		print('\n<There is nothing to save...>\n')  
	else:	
		nameLost=input('Name of file to Lost>> ')
		with open('bajas\\'+nameLost+'.txt', 'w', encoding='utf-16') as wt :
			for key, value in miss.items():
				wt.write(value[0]+' => '+value[1]+'\n')
			


#MENU

print('\n ----- Requesting playlist -----')
extract()

enter = input('\nEnter (or other key): overwrite temp | X: abort operation: ')

if(enter == 'x' or enter == 'X'):
     pass
else: 
    temp()
    input('\nPress Enter to start the playlist checking..')
    process()

    print('\nReport:\n')
    for key, value in miss.items():
         print(key,'['+value[0]+'] => ['+value[1]+']')

    print('\nSaving file before updating..\n')
    
    enter = input('1 - Save lost | 2 - Backup save2.csv | 3 - Both | Other key - Exit : ')
    if enter == '1':
        lost()
    elif enter == '2':
        save(backup=True)
    elif enter == '3':
        print("\nSaving missing list..\n")
        lost()
        print("\nSaving backup..\n")
        save(backup=True)
    else: pass
    
    #Finally save2.csv must be overwritten automatically by temp2.csv in order to update it for the next checking
    save()


    

#print(id_title)

#Note: fix terminal characters