"""
projekt_5.py: pátý projekt do Engeto Online Python Akademie

author: Pavel Dostalík
email: pavel.dostalík94@gmail.com
"""

import sys

import mysql.connector  


def napojeni_k_DB():
    """
    Naváže spojení s databází task_manager.
    Vrací tuple (conn, cursor) při úspěchu, nebo (None, None) při chybě.
    """
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1111",
            database="task_manager"
        )

        cursor = conn.cursor()
        return(conn, cursor)
    
    except mysql.connector.Error as err:
        print(f"Chyba při připojování: {err}")
        return(None, None)

def vytvoreni_tabulky():
    """
    Vytvoří v databázi tabulku 'Ukoly' s definovaným schématem, pokud již neexistuje.
    Po dokončení operace automaticky uzavře kurzor i spojení s databází.
    """
    conn, cursor = napojeni_k_DB()
    if not conn:       
        return
    
    try:
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Ukoly  (
            ID INT AUTO_INCREMENT PRIMARY KEY,
            Nazev VARCHAR(100) NOT NULL,
            Popis TEXT,
            Stav ENUM('nezahájeno', 'probíhá', 'hotovo') DEFAULT 'nezahájeno',
            Datum_vytvoreni DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

    except mysql.connector.Error as err:
        print(f"Chyba: {err}")

    finally:
        cursor.close()
        conn.close()    

def hlavni_menu():
    """
    Zobrazí uživateli seznam dostupných akcí a v cyklu čeká na validní číselnou volbu.
    Vrací řetězec s vybraným číslem položky po ověření jeho existence v menu.
    """
    polozky_menu = ["1. Přidat nový úkol", 
                "2. Zobrazit všechny úkoly",
                "3. aktualizovat úkol", 
                "4. Odstranit úkol", 
                "5. Konec programu"]

    vyber_polozky_menu = True 
    while vyber_polozky_menu:
        print("Správce úkolů - Hlavní menu") 

        for polozka in polozky_menu:
            print(polozka)

        zadana_volba = (input("\nVyberte možnost:  "))
        if zadana_volba.isnumeric() and int(zadana_volba) in range (1, len(polozky_menu)+1): 
            vyber_polozky_menu = False

        else:
            print("Zadejte číselnou hodnotu")
    
    return(zadana_volba)

def validuj_ukol():
    """
    Interaktivně vyžádá od uživatele název a popis úkolu.
    Zajišťuje, aby oba vstupy nebyly prázdné, a vrací je jako dvojici řetězců.
    """
    validace_nazvu_ukolu = True
    while validace_nazvu_ukolu:
        novy_ukol = input("Zadejte název úkolu:  ")

        if novy_ukol == " " or  novy_ukol == "":
            print("Vyplňte znovu název úkolu")

        else:
            validace_nazvu_ukolu = False

    validace_popisu_ukolu = True       
    while validace_popisu_ukolu:
        popis_noveho_ukolu = input("Zadejte popis úkolu:  ")

        if popis_noveho_ukolu == " " or  popis_noveho_ukolu == "":
            print("Vyplňte znovu popis úkolu")

        else:
            validace_popisu_ukolu = False
    
    return novy_ukol, popis_noveho_ukolu  

def pridat_ukol(novy_ukol, popis_noveho_ukolu, conn, cursor):
    """
    Vloží nový úkol do databáze s výchozím stavem 'Nezahajeno'.
    Provádí validaci vstupů a v případě úspěchu potvrdí změny v databázi (commit).
    """
    if not novy_ukol or not novy_ukol.strip():
        raise ValueError("Název úkolu nesmí být prázdný.")
   
    if not popis_noveho_ukolu or not popis_noveho_ukolu.strip():
        raise ValueError("Popis úkolu nesmí být prázdný.")
    
    try:
        sql_prikaz = "INSERT INTO Ukoly (Nazev, Popis, Stav) VALUES (%s, %s, 'Nezahajeno')"
        cursor.execute(sql_prikaz, (novy_ukol, popis_noveho_ukolu))
        conn.commit()
        print("Záznam byl vložen.")

    except mysql.connector.Error as err:
            print(f"Chyba při vkládání dat: {err}")
    
def zobrazit_ukoly(conn, cursor):
    """
    Vyhledá a vypíše všechny nedokončené úkoly seřazené od nejnovějšího.
    Vrací seznam nalezených řádků nebo None v případě chyby při čtení z databáze.
    """
    try:
        cursor.execute("SELECT * FROM Ukoly WHERE Stav IN ('Nezahájeno', 'Probíhá') ORDER BY ID ASC")
        data =  cursor.fetchall()
        if not data:
            print("Seznam úkolů je prázdný")
        
        else:
            for (id, nazev, popis, stav, cas) in data:
                print(f"{id} - {nazev} - {popis} - {stav} - {cas}")
        
        return(data)   
    
    except mysql.connector.Error as err:
        print("Chyba")

def validace_aktualizovany_stav_ukolu():
    """
    Vyzve uživatele k zadání nového stavu úkolu a kontroluje přípustné hodnoty.
    Vrací validovaný řetězec ('probíhá' nebo 'hotovo') pro následný zápis do databáze.
    """
    validni_stav_ukolu = True
    while validni_stav_ukolu:
        aktualizovany_stav_ukolu = input("Zadejte stav úkolu probíhá nebo hotovo: ")

        if aktualizovany_stav_ukolu == "probíhá" or  aktualizovany_stav_ukolu == "hotovo":
            print("Stav ukolu_byl aktualizovan")
            print(aktualizovany_stav_ukolu)
            validni_stav_ukolu = False

        else:
            print("Zadejte stav úkolu znovu, povoleno je pouze: probíhá nebo hotovo")
    
    return aktualizovany_stav_ukolu
    
def aktualizovat_ukol(id_ukolu, aktualizovany_stav_ukolu, conn, cursor):
    """
    Aktualizuje stav konkrétního úkolu v databázi podle jeho ID.
    Ověřuje platnost vstupů a po úspěšném provedení SQL příkazu potvrdí změny.
    """
    if not id_ukolu or not id_ukolu.strip():
        raise ValueError("ID ukolu musí být platné.")

    if not aktualizovany_stav_ukolu or not aktualizovany_stav_ukolu.strip():
        raise ValueError("Povolený stav úkolu je pouze: probíhá nebo hotovo.")

    try:
        cursor.execute("UPDATE Ukoly SET Stav = %s WHERE ID = %s",(aktualizovany_stav_ukolu, id_ukolu))                    
        conn.commit()
        print("Záznam byl aktualizován.")

    except mysql.connector.Error as err:
        print(f"Chyba při aktualizaci dat: {err}")
        
def validace_id_ukolu(conn, cursor):
    """
    Zobrazí aktuální úkoly a vyzve uživatele k zadání ID.
    Ověřuje, zda je vstup číslo a zda se zadané ID skutečně nachází v aktuálním seznamu úkolů.
    """
    aktualni_data_smazani_aktualizace_ukolu = zobrazit_ukoly(conn, cursor)
    if not aktualni_data_smazani_aktualizace_ukolu:
        return 
    
    id_ukolu_validace = True 
    while id_ukolu_validace: 
        id_ukolu = input("Zadejte ID úkolu: ") 
        
        if id_ukolu.isnumeric():
            id_z_db = int(id_ukolu)
            existuje = any(row[0] == id_z_db for row in aktualni_data_smazani_aktualizace_ukolu)

            if existuje:
                return(id_ukolu)

def odstranit_ukol(id_ukolu, conn, cursor):
    """
    Trvale odstraní úkol z databáze na základě poskytnutého ID.
    Po validaci vstupu provede příkaz DELETE a potvrdí změny v databázi.
    """
    if not id_ukolu or not id_ukolu.strip():
        raise ValueError("ID úkolu nesmí být prázdné.")
            
    try:
        cursor.execute("DELETE FROM Ukoly WHERE ID = %s", (id_ukolu,))
        conn.commit()
        print(f"Záznam s ID {id_ukolu} byl smazán.")

    except mysql.connector.Error as err:
        print(f"Chyba při mazání: {err}")
            
def konec_programu():
    """
    Ukončí běh aplikace a vypíše potvrzovací zprávu do konzole. 
    Pomocí systémového volání zajistí okamžité a čisté zavření celého skriptu.
    """
    print("Konec programu")
    sys.exit()        


def logika_appky():
    """
    Zajišťuje hlavní běh aplikace, inicializuje databázi a směruje volby z menu.
    V nekonečné smyčce volá příslušné funkce pro správu úkolů až do ukončení programu.
    """
    Task_Manager2 = True
    vytvoreni_tabulky()
    conn, cursor = napojeni_k_DB() 
    while Task_Manager2: 
        zadana_volba = hlavni_menu()
        if zadana_volba == "1":
            novy_ukol, popis_noveho_ukolu = validuj_ukol()
            pridat_ukol(novy_ukol, popis_noveho_ukolu, conn, cursor)

        elif zadana_volba == "2":
            zobrazit_ukoly(conn, cursor)

        elif zadana_volba == "3":
            id_aktualizovaneho_ukolu = validace_id_ukolu(conn, cursor) 
            aktualizovany_stav_ukolu = validace_aktualizovany_stav_ukolu()
            aktualizovat_ukol(id_aktualizovaneho_ukolu, aktualizovany_stav_ukolu, conn, cursor)   

        elif zadana_volba == "4":
            id_smazaneho_ukolu = validace_id_ukolu(conn, cursor)
            odstranit_ukol(id_smazaneho_ukolu, conn, cursor)

        elif zadana_volba == "5":
            cursor.close()                  
            conn.close()
            konec_programu()


if __name__ == "__main__":
    logika_appky()
main.py
Zobrazování položky main.py.