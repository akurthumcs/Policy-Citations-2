'''Current thoughts that seem important. It seems policy citation == 0 implies policy citation is not included. 
It is possible there is incomplete data'''

#Pipe output to output.txt to get logs, python3 policycitations.py FILENAME.csv >> output.txt (I think), 

import pybliometrics.scopus
import argparse
import pandas


#Will ask for api key if first time using
pybliometrics.scopus.init()

#Parse command line filename argument
parser = argparse.ArgumentParser()
parser.add_argument('filename', help = 'name of file to be opened, should be a csv')
args = parser.parse_args()

#Check file is a csv
try:
    assert args.filename.endswith('.csv')
except AssertionError:
    print('Argument file is not a csv')
    exit()

#Read csv with pandas
articles_data = pandas.read_csv(args.filename)

#Fill all NaN values in the doi column with the string 'NO DOI', checking for NaN explicitly seems a bit more complex than just doing this
articles_data['doi'] = articles_data['doi'].fillna('NO DOI')



#The list of policy citation counts, will be the number if it is found in the search, will be 0(NO DATA) 
#if policy citation data is not found or there are 0 (NO POLICY CITATION IN PLUMX)
#policies citing, will be -1(CITATION NOT FOUND IN PLUMX) if some other error occurs
policy_citation_counts = []

error_type = []

#Remove once working
count = 0

no_doi_count = 0
scopus_error_count = 0
no_citation_data_count = 0
no_pol_cite_data_count = 0


for doi in articles_data['doi']:
    #This is just to make the txt output a little nicer in case you need to run through and take a look 
    print(count)

    #Check if CSV gives DOI
    if doi == 'NO DOI':
        print('DOI not provided in CSV, skipping...')
        count += 1
        policy_citation_counts.append(0)
        error_type.append("NO DOI PROVIDED ERROR")
        no_doi_count += 1
        continue

    curr_doi = str(doi)
      
    #Search for article on scopus using the DOI, if it fails continue
    try:
        article_data = pybliometrics.scopus.PlumXMetrics(curr_doi, 'doi')
    except pybliometrics.scopus.exception.Scopus404Error:
        print("Error finding article in scopus, skippping...")
        count += 1
        policy_citation_counts.append(0)
        error_type.append("ARTICLE NOT FOUND IN SCOPUS ERROR")
        scopus_error_count += 1

        continue

    #This is a way to grab policy citation data, since it is not always included
    policy_citations = None

    #Quick check to make sure article citation data exists in the first place
    if article_data.citation == None:
        print(f'Article with DOI: {curr_doi} found in scopus but no citation data was found')
        policy_citation_counts.append(0)
        error_type.append("ARTICLE FOUND, NO CITATION DATA FOUND")
        count += 1
        no_citation_data_count += 1
        continue

    for metric in article_data.citation:
        if metric.name == 'Policy Citation':
            policy_citations = metric

    #Not 100% sure if the policy citations data doesn't exist that this means there are no policy citations or the data is just incomplete
    if policy_citations == None:
        print(f'Article with DOI: {curr_doi} found and citation data exists(?) but policy citation data not found or is zero(?)')
        policy_citation_counts.append(0)
        error_type.append("ARTICLE FOUND, NO POLICY CITATION DATA FOUND")
        count += 1
        no_pol_cite_data_count += 1
        continue
    #Yay it worked and we found it!
    else:
        print(f'DOI: {curr_doi} \n Policy Citation Count: {policy_citations.total}')
        policy_citation_counts.append(policy_citations.total)
        error_type.append("POLICY CITATION DATA FOUND")
        count += 1

#Convert counts into a Pandas Series
policy_citation_counts = pandas.Series(policy_citation_counts)
policy_citation_counts.rename('Policy Citations')

error_type = pandas.Series(error_type)
error_type.rename('Error Type')

#Add column to previous pandas file
articles_data['Policy Citations'] = policy_citation_counts
articles_data['Error Type'] = error_type

#Export new datafram as a csv now with policy citation data!
articles_data.to_csv('output_articles.csv')

print(f'# w/ no doi: {no_doi_count}')
print(f'# not found in scopus: {scopus_error_count}')
print(f'# found in scopus with no citaiton data: {no_citation_data_count}')
print(f'# found with no policy citation data found: {no_pol_cite_data_count}')

