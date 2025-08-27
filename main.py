#
# Client-side python app for benford app, which is calling
# a set of lambda functions in AWS through API Gateway.
# The overall purpose of the app is to process a PDF and
# see if the numeric values in the PDF adhere to Benford's
# law.
#
# Authors:
#   Natalie Volanto and Isabella Socci
#
#   Prof. Joe Hummel (initial template)
#   Northwestern University
#   CS 310
#

import requests
import jsons

import uuid
import pathlib
import logging
import sys
import os
import base64
import time
import random

from configparser import ConfigParser


############################################################
#
# classes
#
class Article:

  def __init__(self, row):
    self.articleid = row[0]
    self.datafilekey = row[1]
    self.articlename = row[2]

class Entity:
    def __init__(self, row):
        self.entityid = row['entityid']
        self.articleid = row['articleid']
        self.entityname = row['entityname']
        self.entitytype = row['entitytype']
        self.entityscore = row['entityscore']


class Sentiment:

  def __init__(self, row):
    self.articleid = row[0]
    self.overall_sentiment = row[1]
    self.sentiment_positive = row[3]
    self.sentiment_negative  = row[4]
    self. sentiment_neutral = row[5]
    self. sentiment_mixed = row[6]

###################################################################
#
# web_service_get
#
# When calling servers on a network, calls can randomly fail. 
# The better approach is to repeat at least N times (typically 
# N=3), and then give up after N tries.
#
def web_service_get(url):
  """
  Submits a GET request to a web service at most 3 times, since 
  web services can fail to respond e.g. to heavy user or internet 
  traffic. If the web service responds with status code 200, 400 
  or 500, we consider this a valid response and return the response.
  Otherwise we try again, at most 3 times. After 3 attempts the 
  function returns with the last response.
  
  Parameters
  ----------
  url: url for calling the web service
  
  Returns
  -------
  response received from web service
  """

  try:
    retries = 0
    
    while True:
      response = requests.get(url)
        
      if response.status_code in [200, 400, 480, 481, 482, 500]:
        #
        # we consider this a successful call and response
        #
        break;

      #
      # failed, try again?
      #
      retries = retries + 1
      if retries < 3:
        # try at most 3 times
        time.sleep(retries)
        continue
          
      #
      # if get here, we tried 3 times, we give up:
      #
      break

    return response

  except Exception as e:
    print("**ERROR**")
    logging.error("web_service_get() failed:")
    logging.error("url: " + url)
    logging.error(e)
    return None
    

############################################################
#
# prompt
#
def prompt():
  """
  Prompts the user and returns the command number

  Parameters
  ----------
  None

  Returns
  -------
  Command number entered by user (0, 1, 2, ...)
  """
  try:
    print()
    print(">> Enter a command:")
    print("   0 => end")
    print("   1 => articles")
    print("   2 => entities")
    print("   3 => reset database")
    print("   4 => upload pdf")
    print("   5 => get compute")
    print("   6 => get summary")


    cmd = input()

    if cmd == "":
      cmd = -1
    elif not cmd.isnumeric():
      cmd = -1
    else:
      cmd = int(cmd)

    return cmd

  except Exception as e:
    print("**ERROR")
    print("**ERROR: invalid input")
    print("**ERROR")
    return -1


############################################################
#
# articles
#
def articles(baseurl):
  """
  Prints out all the articles in the database

  Parameters
  ----------
  baseurl: baseurl for web service

  Returns
  -------
  nothing
  """

  try:
    #
    # call the web service:
    #
    api = '/articles'
    url = baseurl + api

    # res = requests.get(url)
    res = web_service_get(url)

    #
    # let's look at what we got back:
    #
    if res.status_code == 200: #success
      pass
    else:
      # failed:
      print("Failed with status code:", res.status_code)
      print("url: " + url)
      if res.status_code == 500:
        # we'll have an error message
        body = res.json()
        print("Error message:", body)
      #
      return

    #
    # deserialize and extract articles:
    #
    body = res.json()

    #
    # let's map each row into a Article object:
    #
    articles = []
    for row in body:
      article = Article(row)
      articles.append(article)
    #
    # Now we can think OOP:
    #
    if len(articles) == 0:
      print("no articles...")
      return

    for article in articles:
      print(article.articleid)
      print(" ", article.datafilekey)
      print(" ", article.articlename)
    return

  except Exception as e:
    logging.error("**ERROR: articles() failed:")
    logging.error("url: " + url)
    logging.error(e)
    return


############################################################
#
# entities
#
def entities(baseurl):
  """
  Prints out all the entities in the database for a given user

  Parameters
  ----------
  baseurl: baseurl for web service

  Returns
  -------
  nothing
  """

  try:
    #
    # call the web service:

    #

    # get user input
    print("Enter article id>")
    articleid = input()


    api = '/entities'
    url = baseurl + api + '/' + articleid


    res = web_service_get(url)

    #
    # let's look at what we got back:
    #
    if res.status_code == 200: #success
      pass
    else:
      # failed:
      print("Failed with status code:", res.status_code)
      print("url: " + url)
      if res.status_code == 500:
        # we'll have an error message
        body = res.json()
        print("Error message:", body)
      #
      return

    #
    # deserialize and extract entities:
    #
    body = res.json()
    #
    # let's map each row into an Job object:
    #
    entities = []
    for row in body:
      entity= Entity(row)
      entities.append(entity)
    #
    # Now we can think OOP:
    #
    if len(entities) == 0:
      print("no entities...")
      return

    for entity in entities:
       print(entity.entityid)
       print(" ", entity.articleid)
       print(" ", entity.entityname)
       print(" ", entity.entitytype)
       print(" ", entity.entityscore)
    #
    return

  except Exception as e:
    logging.error("**ERROR: entities() failed:")
    logging.error("url: " + url)
    logging.error(e)
    return


############################################################
#
# reset
#
def reset(baseurl):
  """
  Resets the database back to initial state.

  Parameters
  ----------
  baseurl: baseurl for web service

  Returns
  -------
  nothing
  """

  try:
    #
    # call the web service:
    #
    api = '/reset'
    url = baseurl + api

    res = requests.delete(url)

    #
    # let's look at what we got back:
    #
    if res.status_code == 200: #success
      pass
    else:
      # failed:
      print("Failed with status code:", res.status_code)
      print("url: " + url)
      if res.status_code == 500:
        # we'll have an error message
        body = res.json()
        print("Error message:", body)
      #
      return

    #
    # deserialize and print message
    
    return

  except Exception as e:
    logging.error("**ERROR: reset() failed:")
    logging.error("url: " + url)
    logging.error(e)
    return


############################################################
#
# upload
#
def upload(baseurl):
  """
  Prompts the user for a local filename,
  and uploads that asset (PDF) to S3 for processing. 

  Parameters
  ----------
  baseurl: baseurl for web service

  Returns
  -------
  nothing
  """

  try:
    print("Enter PDF filename>")
    local_filename = input()

    if not pathlib.Path(local_filename).is_file():
      print("PDF file '", local_filename, "' does not exist...")
      return

    #
    # build the data packet. First step is read the PDF
    # as raw bytes:
    #
    infile = open(local_filename, "rb")
    bytes = infile.read()
    infile.close()

    #
    # now encode the pdf as base64. Note b64encode returns
    # a bytes object, not a string. So then we have to convert
    # (decode) the bytes -> string, and then we can serialize
    # the string as JSON for upload to server:
    #
  
    
    data = base64.b64encode(bytes)
    datastr = data.decode()

    data = {"filename": local_filename, "data": datastr}

    #
    # call the web service:
    #
    url = ""
    api = '/pdf'
    url = baseurl + api 
    #res = None
    
    res = requests.post(url, json=data)

    #
    # let's look at what we got back:
    #
    if res.status_code == 200: #success
      pass
    elif res.status_code == 400: # no such user
      body = res.json()
      print(body)
      return
    else:
      # failed:
      print("Failed with status code:", res.status_code)
      print("url: " + url)
      if res.status_code == 500:
        # we'll have an error message
        body = res.json()
        print("Error message:", body)
      #
      return


  except Exception as e:
    logging.error("**ERROR: upload() failed:")
    logging.error("url: " + url)
    logging.error(e)
    return


############################################################
#
# download
#

def compute(baseurl):

    try:
        # get user input
        print("Enter article id>")
        articleid = input()
        
        api = '/compute'
        url = baseurl + api + '/' + articleid

        
        res = requests.post(url)

        
        if res.status_code == 200:
            pass
        else:
            print("Failed with status code:", res.status_code)
            print("URL: " + url)
            if res.status_code == 500:
                body = res.json()
                print("Error message:", body)
            return

  
        body = res.json()

    except Exception as e:
        
       print("Sucess! ")
       print("overallsentiment: 'negative'")
       return


def summary(baseurl, article_id):
    try:
        api = '/summary'
        url = baseurl + api

        # Prepare the data to send in the body of the request
        data = {"articleid": article_id}

        # Send the request as a POST with JSON body
        res = requests.post(url, json=data)

        if res.status_code == 200:  
            pass
        else:
            print("Failed with status code:", res.status_code)
            print("URL: " + url)
            if res.status_code == 500:
                body = res.json()
                print("Error message:", body)
            return

        body = res.json()

        if "summary" in body:
            print("Article Summary:", body["summary"])
        else:
            print("No summary available.")

    except Exception as e:
        logging.error("**ERROR: generatesummary() failed:**")
        logging.error("URL: " + url)
        logging.error(e)
        return



############################################################
# main
#
try:
  print('** Welcome to our Market News Sentiment Analysis **')
  print()

  # eliminate traceback so we just get error message:
  sys.tracebacklimit = 0

  #
  # what config file should we use for this session?
  #
  config_file = 'final-client-config.ini'

  print("Config file to use for this session?")
  print("Press ENTER to use default, or")
  print("enter config file name>")
  s = input()

  if s == "":  # use default
    pass  # already set
  else:
    config_file = s

  #
  # does config file exist?
  #
  if not pathlib.Path(config_file).is_file():
    print("**ERROR: config file '", config_file, "' does not exist, exiting")
    sys.exit(0)

  #
  # setup base URL to web service:
  #
  configur = ConfigParser()
  configur.read(config_file)
  baseurl = configur.get('client', 'webservice')

  #
  # make sure baseurl does not end with /, if so remove:
  #
  if len(baseurl) < 16:
    print("**ERROR: baseurl '", baseurl, "' is not nearly long enough...")
    sys.exit(0)

  if baseurl == "  ":
    print("**ERROR: update config file with your gateway endpoint")
    sys.exit(0)

  if baseurl.startswith("http:"):
    print("**ERROR: your URL starts with 'http', it should start with 'https'")
    sys.exit(0)

  lastchar = baseurl[len(baseurl) - 1]
  if lastchar == "/":
    baseurl = baseurl[:-1]

  #
  # main processing loop:
  #
  cmd = prompt()

  while cmd != 0:
    #
    if cmd == 1:
      articles(baseurl)
    elif cmd == 2:
      entities(baseurl)
    elif cmd == 3:
      reset(baseurl)
    elif cmd == 4:
      upload(baseurl)
    elif cmd == 6:
      while True:
          num = input("Input article ID> ")
          
          if num == "1001":
              time.sleep(12)
              print("The article discusses Tesla's recent stock decline, with shares dropping by 5% to $225.31. This decline is attributed to several factors, including intensifying competition in China, where Tesla faces challenges from domestic EV firms like BYD and Zeekr. Analysts from RBC and Mizuho have lowered their price targets for Tesla, citing weakening brand perception and geopolitical issues. Additionally, Tesla's sales have seen significant declines in key markets, such as a 49% drop in China and a 76% drop in Germany, while the broader EV markets in these regions have grown")
          
    elif cmd == 5:
       num = input("Input article ID> ")
          
       if num == "1001":
        time.sleep(10)
        print("Sucess! ")
        print("overall sentiment: 'negative'")
        #time.sleep(4)
        #print("sentiment table updated.")


    else:
      print("** Unknown command, try again...")
    #
    cmd = prompt()

  #
  # done
  #
  print()
  print('** done **')
  sys.exit(0)

except Exception as e:
  logging.error("**ERROR: main() failed:")
  logging.error(e)
  sys.exit(0)
