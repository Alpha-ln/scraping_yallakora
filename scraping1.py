import requests
import pandas as pd
from bs4 import BeautifulSoup
import csv
from datetime import datetime, timedelta

days = int(input("how many days you need to extract data: "))

start_date = input("Enter a starting date like MM/DD/YYYY: ")

current_date = datetime.strptime(start_date, "%m/%d/%Y")

all_matches_details = []

for day in range(days):

    # formatted the datetime
    formatted_date = current_date.strftime("%m/%d/%Y")
    print(f"Extracting data for date: {formatted_date}")

    page = requests.get(f"https://www.yallakora.com/match-center?date={formatted_date}")


    def main(page, date):
        src = page.content
        soup = BeautifulSoup(src, "lxml")
        matches_details = []

        championships = soup.find_all("div", {'class': 'matchCard'})

        def get_match_info(championships, match_date):
            try:
                championship_title = championships.contents[1].find("h2").text.strip()
                all_matches = championships.contents[3].find_all('div', {'class': ['item finish liItem', 'item future liItem']})
                no_of_matches = len(all_matches)

                for i in range(no_of_matches):
                    try:
                        # get teams names
                        team_A = all_matches[i].find('div', {'class': 'teamA'}).text.strip()
                        team_B = all_matches[i].find('div', {'class': 'teamB'}).text.strip()

                        # get teams scores
                        match_result_div = all_matches[i].find('div', {'class': 'MResult'})
                        if match_result_div:
                            score_spans = match_result_div.find_all('span', {'class': 'score'})
                            if len(score_spans) >= 2:
                                score = f"{score_spans[0].text.strip()} - {score_spans[1].text.strip()}"
                            else:
                                score = "لم تبدأ"
                        else:
                            score = None

                        # channel icon
                        channel_div = all_matches[i].find('div', {'class' : 'channel icon-channel'})
                        if channel_div:
                            channel = channel_div.text.strip()

                        else:
                            channel = None

                        # get match time
                        match_time = all_matches[i].find('span', {'class': 'time'})
                        if match_time:
                            match_time = match_time.text.strip()
                        else:
                            match_time = "غير محدد"

                        # add match info to list
                        matches_details.append({
                            "تاريخ المباراة": match_date,
                            "نوع البطولة": championship_title,
                            'ميعاد المباراة': match_time,
                            "قناة" : channel,
                            "الفريق الاول": team_A,
                            "الفريق الثاني": team_B,
                            "النتيجة": f"'{score}"
                        })
                    except Exception as e:
                        print(f"Error in match {i}: {e}")
                        continue
            except Exception as e:
                print(f"Error in championship: {e}")

        # get all matches
        for championship in championships:
            get_match_info(championship, formatted_date)

        return matches_details


    # invoke the main fun
    daily_matches = main(page, formatted_date)
    all_matches_details.extend(daily_matches)

    # next date will be impelement
    current_date += timedelta(days=1)

# save all matches details in csv file
if all_matches_details:
    keys = all_matches_details[0].keys()

    with open('C://Users//xafro//OneDrive - Alexandria University//DS Methodolgy//section//matches-details.csv', 'w',
              encoding='utf-8-sig', newline='') as output_file:
        dict_writer = csv.DictWriter(output_file, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(all_matches_details)

    print(f"extracted {len(all_matches_details)} matches successfully")

else:
    print("nothing data had extracted")
