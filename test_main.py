"""
projekt_5.py: pátý projekt do Engeto Online Python Akademie

author: Pavel Dostalík
email: pavel.dostalík94@gmail.com
"""


import mysql.connector
import pytest

from main import pridat_ukol, aktualizovat_ukol, odstranit_ukol

#   FIXTURES
@pytest.fixture(autouse=True)
def vytvoreni_a_smazani_test_tabulky():
    """
    Automaticky připraví testovací tabulku před každým testem a po jeho skončení 
    ji vyčistí pomocí TRUNCATE, aby testy byly navzájem nezávislé.
    """
    conn, cursor = napojeni_k_test_DB()
    cursor.execute('''
            CREATE TABLE IF NOT EXISTS Ukoly (
                ID INT AUTO_INCREMENT PRIMARY KEY,
                Nazev VARCHAR(100) NOT NULL,
                Popis TEXT,
                Stav ENUM('nezahájeno', 'probíhá', 'hotovo') DEFAULT 'nezahájeno',
                Datum_vytvoreni DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
    yield 

    cursor.execute("TRUNCATE TABLE Ukoly")
    cursor.close()                  
    conn.close()


#   Testovaci DB konektor
def napojeni_k_test_DB():
    """
    Zajišťuje izolované připojení k testovací databázi pro potřeby unit testů.
    Pomocí 'yield' poskytuje spojení a kurzor a po skončení testu je bezpečně uzavře.
    """
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1111",
            database="test_task_manager"
        )
        cursor = conn.cursor()
      
    except mysql.connector.Error as err:
        print(f"Chyba: {err}")
    
    return conn, cursor

#   TESTY - pridat ukol
def test_pridat_ukol_ok():
    """
    Ověřuje úspěšné vložení nového úkolu do databáze.
    Test kontroluje, zda se data v tabulce shodují se zadaným názvem a popisem.
    """
    conn, cursor = napojeni_k_test_DB()
    pridat_ukol("test_ukol", "test_popis_ukolu", conn, cursor)
    cursor.execute("SELECT Nazev, Popis FROM Ukoly WHERE Nazev = 'test_ukol'")
    vysledek = cursor.fetchone()
    cursor.close()                  
    conn.close()

    assert vysledek is not None
    assert vysledek[0] == "test_ukol"
    assert vysledek[1] == "test_popis_ukolu"

def test_pridat_ukol_ko_nazev():
    """
    Ověřuje, že funkce správně vyvolá ValueError při pokusu o vložení úkolu s prázdným názvem.
    Test simuluje zadání mezery a kontroluje shodu chybové hlášky.
    """
    conn, cursor = napojeni_k_test_DB()
  
    with pytest.raises(ValueError, match="Název úkolu nesmí být prázdný"):
        pridat_ukol(" ", "test_popis_ukolu", conn, cursor)
      
    cursor.close()                  
    conn.close()
        
def test_pridat_ukol_ko_popis():
    """
    Ověřuje, že funkce vyvolá ValueError, pokud je popis úkolu prázdný nebo obsahuje jen mezery.
    Test potvrzuje, že validace vstupů v 'pridat_ukol' funguje konzistentně pro všechna pole.
    """
    conn, cursor = napojeni_k_test_DB()
  
    with pytest.raises(ValueError, match="Popis úkolu nesmí být prázdný"):
        pridat_ukol("test_nazev", " ", conn, cursor)

    cursor.close()                  
    conn.close()

#   TESTY - aktualizovat_ukol
def test_aktualizovat_ukol_ok_hotovo():
    """
    Testuje úspěšnou změnu stavu existujícího úkolu na 'Hotovo'.
    Ověřuje, že se změna správně propíše do databáze pro konkrétní ID úkolu.
    """
    conn, cursor = napojeni_k_test_DB()
    
    pridat_ukol("test_ukol", "test_popis", conn, cursor)

    cursor.execute("SELECT ID FROM Ukoly WHERE Nazev = 'test_ukol'")
    id_ukolu = cursor.fetchone()[0]
    
    aktualizovat_ukol(str(id_ukolu), "hotovo", conn, cursor)
    
    cursor.execute("SELECT Stav FROM Ukoly WHERE ID = %s", (id_ukolu,))
    vysledek = cursor.fetchone()
    
    assert vysledek is not None
    assert vysledek[0] == "hotovo"
    
    cursor.close()                  
    conn.close()

def test_aktualizovat_ukol_ok_probiha():
    """
    Ověřuje správnou aktualizaci stavu úkolu na hodnotu 'Probíhá'.
    Test potvrzuje, že systém korektně ukládá a načítá stavy s diakritikou.
    """
    conn, cursor = napojeni_k_test_DB()
    
    pridat_ukol("test_ukol", "test_popis", conn, cursor)
    cursor.execute("SELECT ID FROM Ukoly WHERE Nazev = 'test_ukol'")
    id_ukolu = cursor.fetchone()[0]
    
    aktualizovat_ukol(str(id_ukolu), "probíhá", conn, cursor)
    
    cursor.execute("SELECT Stav FROM Ukoly WHERE ID = %s", (id_ukolu,))
    vysledek = cursor.fetchone()
    
    assert vysledek is not None
    assert vysledek[0] == "probíhá"

    cursor.close() 
    conn.close()

def test_aktualizovat_ukol_ko_prazdne_id():
    """
    Ověřuje, že funkce vyvolá ValueError, pokud je ID úkolu pro aktualizaci prázdné.
    Test simuluje zadání mezery místo ID a kontroluje příslušnou chybovou hlášku.
    """
    conn, cursor = napojeni_k_test_DB()
    
    with pytest.raises(ValueError, match="ID ukolu musí být platné."):
        aktualizovat_ukol(" ", "Hotovo", conn, cursor)

    cursor.close() 
    conn.close()

def test_aktualizovat_ukol_ko_prazdny_stav():
    """
    Ověřuje, že funkce vyvolá ValueError, pokud je nový stav úkolu prázdný.
    Test potvrzuje ochranu databáze před vložením neplatných nebo prázdných hodnot stavu.
    """
    conn, cursor = napojeni_k_test_DB()
    
    with pytest.raises(ValueError, match="Povolený stav úkolu je pouze: Probíhá nebo Hotovo."):
        aktualizovat_ukol("1", " ", conn, cursor)

    cursor.close() 
    conn.close()
    
#   TESTY - odstranit_ukol
def test_odstranit_ukol_ok():
    """
    Ověřuje úspěšné odstranění úkolu z databáze podle jeho ID.
    Test potvrdí, že po smazání již záznam s daným ID nelze v tabulce vyhledat.
    """
    conn, cursor = napojeni_k_test_DB()
    
    pridat_ukol("test_ukol", "test_popis", conn, cursor)
    cursor.execute("SELECT ID FROM Ukoly WHERE Nazev = 'test_ukol'")
    id_ukolu = cursor.fetchone()[0]
    
    odstranit_ukol(str(id_ukolu), conn, cursor)
    
    cursor.execute("SELECT ID FROM Ukoly WHERE ID = %s", (id_ukolu,))
    vysledek = cursor.fetchone()

    assert vysledek is None

    cursor.close() 
    conn.close()

def test_odstranit_ukol_ko_prazdne_id():
    """
    Ověřuje, že funkce pro smazání vyvolá ValueError při zadání prázdného ID.
    Test kontroluje, zda systém správně zachytí neplatný vstup dříve, než dojde k SQL dotazu.
    """
    conn, cursor = napojeni_k_test_DB()
    
    with pytest.raises(ValueError, match="ID úkolu nesmí být prázdné."):
        odstranit_ukol(" ", conn, cursor)

    cursor.close() 
    conn.close()
