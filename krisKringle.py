#!/usr/bin/python

USER = ''
PW = ''
SPREADSHEET = 'PYTEST'
TABLE = 'Sheet1'

# try:
#     from xml.etree import ElementTree
# except ImportError:
#     from elementtree import ElementTree
import gdata.spreadsheet.text_db
import gdata.service
import gdata.spreadsheet
import random

def main():
    db_client = gdata.spreadsheet.text_db.DatabaseClient(USER, PW)
    dbs = db_client.GetDatabases(None, SPREADSHEET)
    kringle_db = dbs[0]
    # TODO better error handling
    kringle_table = kringle_db.GetTables(None, TABLE)[0]
    kringles = kringle_table.GetRecords(3, 999999)
    # gdata automatically returns only rows that have data.

    clanSizes = clanSizesWithKringles(kringles)

    # key makes it sort by each kringle's clan size.
    # reverse=True makes this sort largest-to-smallest instead of smallest-to-largest.
    kringles.sort(key=lambda kringle: clanSizes[kringle.content['clan']], reverse=True)

    unassignedKringles = set(kringles)

    for giverIndex, giver in enumerate(kringles):
        candidates = candidatesForGiver(giver, unassignedKringles)
        if len(candidates) == 0:
            print 'error: no candidates for giver %r %r' % (giver.content['firstname'], giver.content['lastname'])
            continue

        kringleIndex = random.randrange(len(candidates))
        recipient = candidates[kringleIndex]
        print '%s %s (index %d, clan %r) gives to %s %s (clan %r)' % (giver.content['firstname'], giver.content['lastname'], kringleIndex, giver.content['clan'], recipient.content['firstname'], recipient.content['lastname'], recipient.content['clan'])
        giver.content['kringlerowindex'] = str(kringleIndex + 3)
        giver.content['kringlefirstname'] = recipient.content['firstname']
        giver.content['kringlelastname'] = recipient.content['lastname']
        giver.Push()
        unassignedKringles.remove(recipient)

    # hat = Hat()
    #
    # # Add all the Kringles to the Hat
    # for kringle in kringles:
    #     hat.add(kringle)
    #
    # # Now let each Kringle draw from the Hat
    # for kringle in kringles:
    #     hat.draw(kringle)

def clanSizesWithKringles(kringles):
    sizes = {}
    for kringle in kringles:
        clan = kringle.content['clan']
        if clan not in sizes:
            sizes[clan] = 0
        sizes[clan] += 1
    return sizes

def candidatesForGiver(giver, unassignedKringles):
    giverClan = giver.content['clan']
    candidates = [kringle for kringle in unassignedKringles if kringle.content['clan'] != giverClan]
    return candidates

if __name__ == '__main__':
    main()