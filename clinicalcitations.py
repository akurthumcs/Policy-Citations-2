import pybliometrics.scopus as scopus
import argparse
import pandas

scopus.init()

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
articles_data['doi'] = articles_data['DOI'].fillna('NO DOI')

clincal_citation_counts = []

error_type = []

count = 0 

no_doi_count = 0
scopus_error_count = 0
no_citation_data_count = 0
no_clin_cite_data_count = 0

for doi in articles_data['DOI']:
    #This is just to make the txt output a little nicer in case you need to run through and take a look
    print(count)
    #Check if CSV gives DOI
    if doi == 'NO DOI':
        print('DOI not provided in CSV, skipping...')
        clincal_citation_counts.append(0)
        error_type.append("NO DOI PROVIDED ERROR")
        no_doi_count += 1
        continue

    curr_doi = str(doi)

    #Search for article on scopus using the DOI, if it fails continue
    try:
        article_data = scopus.PlumXMetrics(curr_doi, 'doi')
    except scopus.exception.Scopus404Error:
        print("Error finding article in scopus, skippping...")
        count += 1
        clincal_citation_counts.append(0)
        error_type.append("ARTICLE NOT FOUND IN SCOPUS ERROR")
        scopus_error_count += 1

        continue

    clinical_citations = None

    if article_data.citation == None:
         print(f'Article with DOI: {curr_doi} found in scopus but no citation data was found')
         clincal_citation_counts.append(0)
         error_type.append("ARTICLE FOUND NO CITATION DATA ERROR")
         count += 1
         no_citation_data_count += 1
         continue
    
    print(article_data.citation)
    
    for metric in article_data.citation:
        print(metric)
        print(metric.name)
        if metric.name == 'PubMed Guidelines':
            clinical_citations = metric
            
    if clinical_citations == None:
         print(f'Article with DOI: {curr_doi} found and citation data exists(?) but clinical citation data not found or is zero(?)')
         clincal_citation_counts.append(0)
         error_type.append("NO CLINICAL CITATION DATA ERROR")
         count += 1
         no_clin_cite_data_count += 1
         continue
    else:
         print(f'DOI: {curr_doi} \n Clinical Citation Count: {clinical_citations.total}')
         clincal_citation_counts.append(clinical_citations.total)
         error_type.append("CLINICAL CITATION DATA FOUND")
         count += 1

#Converts counts into a panda series
clincal_citation_counts = pandas.Series(clincal_citation_counts)
clincal_citation_counts.rename('Clinical Citations')

error_type = pandas.Series(error_type)
error_type.rename('Error Type') 

#Add columns to previous pandas dataframe
articles_data['Clinical Citations'] = clincal_citation_counts
articles_data['Error Type'] = error_type

#Export new datafram as a csv now with policy citation data!
articles_data.to_csv('output_articles.csv')

print(f'# w/ no doi: {no_doi_count}')
print(f'# not found in scopus: {scopus_error_count}')
print(f'# found in scopus with no citaiton data: {no_citation_data_count}')
print(f'# found with no clinical citation data found: {no_clin_cite_data_count}')

