import psycopg2
from tabulate import tabulate
"""
Note: It's essential never to include database credentials in code pushed to GitHub. 
Instead, sensitive information should be stored securely and accessed through environment variables or similar. 
However, in this particular exercise, we are allowing it for simplicity, as the focus is on a different aspect.
Remember to follow best practices for secure coding in production environments.
"""

############## KÖRA KODEN ################
#Öppna terminalen

# laptop: scp "C:\Users\CNG\OneDrive\KTH\DD1368 Databasteknik för D\Module 4\connect.py" elinys@staff-shell-1.sys.kth.se:~/Documents/
# hemma: scp "C:\Users\elias\OneDrive\KTH\DD1368 Databasteknik för D\Module 4\connect.py" elinys@staff-shell-1.sys.kth.se:~/Documents/
# Skriv lösen

# ssh elinys@staff-shell-1.sys.kth.se
# skriv lösen

# cd Documents
# python3 connect.py

############# Logga in i databasen #####################
# Kod för att komma in i databasen: psql -h psql-dd1368-ht26.sys.kth.se
# Lösenord: 8s6Lvzde

############# Ställa om databasen ######################
# Gå in i schemat i databasen

#\i /home/e/l/elinys/Documents/mondial-drop-tables.psql
#\i /home/e/l/elinys/Documents/mondial-schema.psql
#\i /home/e/l/elinys/Documents/mondial-inputs-1.psql

# Acquire a connection to the database by specifying the credentials.
conn = psycopg2.connect(
    host="psql-dd1368-ht26.sys.kth.se", 
    database="elinys",
    user="elinys",
    password="8s6Lvzde",
    options = "-c search_path=lab3")
print(conn)

# Create a cursor. The cursor allows you to execute database queries.
cur = conn.cursor()

def get_airports():
    iata = input("Please enter the IATA-code (empty or partial is okay): ")
    name = input("Please enter the airport-name (empty or partial is okay): ")

    query = """SELECT 
                    Name, 
                    IATACode,
                    Country 
                FROM Airport
                WHERE IATACode LIKE %s AND Name LIKE %s;
            """  
    cur.execute(query, (f"%{iata}%", f"%{name}%"))
    result = cur.fetchall()
    headers = ["Name", "IATA", "Country"]
    print(tabulate(result, headers= headers, tablefmt="rounded_grid", floatfmt=".0f"))

def get_countries_by_language():
    language = input("Please enter a language: ")
    query = f"""SELECT 
                Country.Name, 
                ROUND(Country.Population * Spoken.Percentage / 100) AS speakers
            FROM Country
            JOIN Spoken ON Country.Code = Spoken.Country
            WHERE Spoken.Language = %s
            ORDER BY speakers DESC NULLS LAST;
            """
    cur.execute(query, (f"{language.capitalize()}", ))
    result = cur.fetchall()
    headers = ["Country", "Speakers"]
    print(tabulate(result, headers= headers, tablefmt="rounded_grid", floatfmt=".0f"))

def insert_deserts():
    #Gather inputs
    name = input("What is the name of the desert: ")
    area = float(input("What is the area: "))
    province = input("What is the province: ")
    country = input("In what country (code) is the desert: ")
    coordinates = input("What are the coordinates (seperate x and y by a comma): ")

    # Check if the country code and province exists

    query = f"""
            SELECT * 
            FROM Province
            WHERE Name = %s AND Country = %s; 
            """  
    cur.execute(query, (f"{province}", f"{country}"))

    if [] == cur.fetchall():
        print("The province does not exists! ")
        return 

    # Check so that the country has less than 20 countries already
    
    query = """
            SELECT distinct Desert
            FROM geo_desert
            WHERE Country = %s;
            """  
    cur.execute(query, (f"{country}",))
    desert_result = cur.fetchall()

    if len(desert_result) >= 20: 
        print("Maximum number of deserts is already reached for this country, insertion blocked. ")
        return
    
    # Check if the desert exists in the desert table

    query = """
            SELECT * 
            FROM Desert
            WHERE Name = %s;
            """  
    cur.execute(query, (f"{name}",))
    desert_result = cur.fetchall()

    # Insert into desert table 
    if [] == desert_result:
        # Check so that the area is not more than 30 times larger than the area of the province

        query = """
                SELECT area
                FROM Province
                WHERE Name = %s AND Country = %s;
                """  
        cur.execute(query, (f"{province}", f"{country}"))
        province_result = cur.fetchall()

        if province_result[0][0]*30 < area:
            print("The deserts area is more than 30 times the size of the province, insertion blocked. ")
            return

        # Insert into desert table 
        x, y = coordinates.strip().split(",")
        query = """
            INSERT INTO desert 
            VALUES (%s,%s,ROW(%s, %s)::geocoord);
        """  
        cur.execute(query, (f"{name}", area, x, y))
        conn.commit()
        print("Value succesfully inserted into Desert. ")

    # Check so that the desert does not already span 9 countries (not above since it cannot span any countries if it does not exist)
    
    query = """
            SELECT distinct province
            FROM geo_desert
            WHERE Desert = %s;
            """  
    cur.execute(query, (f"{name}",))
    desert_result = cur.fetchall()

    if len(desert_result) >= 9:
        print("Maximum number of provinces is already reached, insertion blocked. ")
        return

    #Insert into geo_desert table
    query = """
        INSERT INTO geo_desert 
        VALUES (%s,%s,%s);
    """  
    cur.execute(query, (f"{name}", f"{country}", f"{province}"))
    conn.commit()
    print("Value succesfully inserted into geo_Desert. ")

def sql_insertion():
    #Print the table before injection
    query = f"""
            Select * 
            FROM politics 
            WHERE 
                country = 'AD' AND 
                dependent ='GB';
            """  
    cur.execute(query)
    result = cur.fetchall()
    print(tabulate(result, tablefmt="rounded_grid", floatfmt=".0f"))

    #Execute the injection
    #Ask for input
    usersearch = input("What is the name of the mountain: ")

    #SQL-injection input: '; delete from politics where country = 'AD' AND dependent ='GB' AND '%' = '

    query = f"""
            SELECT * 
            FROM mountain
            WHERE name LIKE 
        """ + "'%" + usersearch + "%';" 
    cur.execute(query)
    #result = cur.fetchall() ##################FÅR JAG GÖRA SÅHÄR DÄR JAG ÄNDRAR KODEN FÖR ATT DEN INTE SKA GE ERRORS NÄR JAG FÖRSÖKER FÖRSTÖRA DEN? 
    #print(tabulate(result, tablefmt="rounded_grid", floatfmt=".0f"))

    #Print the table after injection
    query = f"""
            Select * 
            FROM politics 
            WHERE 
                country = 'AD' AND 
                dependent ='GB';
            """  
    cur.execute(query)
    result = cur.fetchall()
    print(tabulate(result, tablefmt="rounded_grid", floatfmt=".0f"))

    conn.commit()

if __name__ == "__main__":
    keep_going = True

    while keep_going:
        choice = input(
            """ Choose 1. to search for an airport\n
                Choose 2. to search for a langauge\n
                Choose 3. to create a new desert\n
                Choose 4. to make the sql-injection attack\n
                Choose 5. to exit\n
                Choice: """)

        try:
            choice = int(choice)
        except:
            print("Not an integer, try again")

        if choice == 1:
            get_airports()
        elif choice == 2: 
            get_countries_by_language()
        elif choice == 3: 
            insert_deserts()
        elif choice == 4:
            sql_insertion()
        elif choice == 5: 
            keep_going = False
        else: 
            print("Not a valid integer, try again")

    conn.close()