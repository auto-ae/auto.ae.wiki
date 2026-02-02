import os
import json
import shutil

# JSON Plan from previous tool output
PLAN = {
  "renames": [
    { "id": 4,  "old": "004-Supported-Countries.md", "new": "004-Supported-GCC-Countries.md", "path": "01_Platform" },
    { "id": 7,  "old": "007-AUTO-AE-Mobile-Apps-Overview.md", "new": "007-AUTO.AE-Mobile-Apps-Overview.md", "path": "01_Platform" },
    { "id": 29, "old": "029-Driving-in-other-Emirates.md", "new": "029-Mileage-Rules.md", "path": "03_Renting" },
    { "id": 30, "old": "030-Crossing-Borders.md", "new": "030-Delivery-and-Pickup.md", "path": "03_Renting" },
    { "id": 31, "old": "031-Fuel-Policies.md", "new": "031-Rental-Agreement-Basics.md", "path": "03_Renting" },
    { "id": 32, "old": "032-Mileage-Limits-Explained.md", "new": "032-Rental-Scams.md", "path": "03_Renting" },
    { "id": 33, "old": "033-Common-Rental-Mistakes.md", "new": "033-Accidents-and-Claims.md", "path": "03_Renting" },
    { "id": 34, "old": "034-Returning-the-Car.md", "new": "034-Renting-for-Tourists.md", "path": "03_Renting" },
    { "id": 35, "old": "035-Understanding-VIP-Numbers.md", "new": "035-What-Are-VIP-Plates.md", "path": "04_VIP" },
    { "id": 36, "old": "036-Searching-for-VIP-Plates.md", "new": "036-Browsing-Plates.md", "path": "04_VIP" },
    { "id": 37, "old": "037-Plate-Listing-Details.md", "new": "037-Plate-Listing-Page.md", "path": "04_VIP" },
    { "id": 38, "old": "038-Emirates-and-Codes-Explained.md", "new": "038-Plate-Formats.md", "path": "04_VIP" },
    { "id": 39, "old": "039-Buying-a-Plate.md", "new": "039-Contacting-Plate-Sellers.md", "path": "04_VIP" },
    { "id": 40, "old": "040-Selling-Your-Plate.md", "new": "040-Plate-Transfer-Basics.md", "path": "04_VIP" },
    { "id": 41, "old": "041-Transfer-Procedure.md", "new": "041-Plate-Pricing-Factors.md", "path": "04_VIP" },
    { "id": 42, "old": "042-Pricing-and-Valuation.md", "new": "042-Plate-Fraud-Prevention.md", "path": "04_VIP" },
    { "id": 43, "old": "043-Common-Mistakes-VIP.md", "new": "043-Required-Documents.md", "path": "04_VIP" },
    { "id": 44, "old": "044-Investment-Potential.md", "new": "044-VIP-Plates-FAQ.md", "path": "04_VIP" },
    { "id": 45, "old": "045-Showroom-Overview.md", "new": "045-Showroom-Profiles.md", "path": "05_Showrooms" },
    { "id": 47, "old": "047-Showroom-Profile-Features.md", "new": "047-Verified-Showrooms.md", "path": "05_Showrooms" },
    { "id": 48, "old": "048-Browsing-Dealer-Inventory.md", "new": "048-Contacting-Showrooms.md", "path": "05_Showrooms" },
    { "id": 49, "old": "049-Contacting-Dealerships.md", "new": "049-Dealer-Best-Practices.md", "path": "05_Showrooms" },
    { "id": 50, "old": "050-Dealer-Services.md", "new": "050-Uploading-Inventory.md", "path": "05_Showrooms" },
    { "id": 51, "old": "051-Dealer-Locations-Map.md", "new": "051-Managing-Listings.md", "path": "05_Showrooms" },
    { "id": 52, "old": "052-Following-a-Showroom.md", "new": "052-Handling-Leads.md", "path": "05_Showrooms" },
    { "id": 53, "old": "053-Becoming-a-Dealer.md", "new": "053-Dealer-Reputation.md", "path": "05_Showrooms" },
    { "id": 54, "old": "054-Common-Mistakes-Dealers.md", "new": "054-Dealer-FAQ.md", "path": "05_Showrooms" },
    { "id": 55, "old": "055-Catalog-Overview.md", "new": "055-What-Is-the-Catalog.md", "path": "06_Catalog" },
    { "id": 56, "old": "056-Browsing-Brands-and-Models.md", "new": "056-Brands-and-Models.md", "path": "06_Catalog" },
    { "id": 57, "old": "057-Understanding-Generations.md", "new": "057-Generations-and-Trims.md", "path": "06_Catalog" },
    { "id": 58, "old": "058-Car-Specifications-Page.md", "new": "058-Comparing-Models.md", "path": "06_Catalog" },
    { "id": 59, "old": "059-Comparing-Cars.md", "new": "059-Popular-Models-in-GCC.md", "path": "06_Catalog" },
    { "id": 60, "old": "060-Understanding-Trims.md", "new": "060-Body-Types.md", "path": "06_Catalog" },
    { "id": 61, "old": "061-Interpreting-Specs.md", "new": "061-Fuel-Types.md", "path": "06_Catalog" },
    { "id": 62, "old": "062-Catalog-vs-For-Sale.md", "new": "062-Drivetrain-Types.md", "path": "06_Catalog" },
    { "id": 63, "old": "063-Mobile-Catalog-Features.md", "new": "063-Features-Explained.md", "path": "06_Catalog" },
    { "id": 64, "old": "064-Sharing-Car-Specs.md", "new": "064-Catalog-FAQ.md", "path": "06_Catalog" },
    { "id": 65, "old": "065-Importance-of-Quality-Ads.md", "new": "065-Photo-Guidelines.md", "path": "07_Listings_Quality" },
    { "id": 66, "old": "066-Taking-the-Perfect-Photo.md", "new": "066-Writing-Listing-Titles.md", "path": "07_Listings_Quality" },
    { "id": 67, "old": "067-Writing-a-Selling-Description.md", "new": "067-Writing-Descriptions.md", "path": "07_Listings_Quality" },
    { "id": 68, "old": "068-Setting-the-Right-Price.md", "new": "068-Pricing-Tips.md", "path": "07_Listings_Quality" },
    { "id": 69, "old": "069-Video-Walkthroughs.md", "new": "069-Mandatory-Fields.md", "path": "07_Listings_Quality" },
    { "id": 70, "old": "070-Common-Rejection-Reasons-Moderation.md", "new": "070-Common-Listing-Errors.md", "path": "07_Listings_Quality" },
    { "id": 71, "old": "071-Featured-vs-Standard-Ads.md", "new": "071-Editing-Listings.md", "path": "07_Listings_Quality" },
    { "id": 72, "old": "072-Turbo-Sale-Options.md", "new": "072-Trusted-Listings.md", "path": "07_Listings_Quality" },
    { "id": 73, "old": "073-Managing-Active-Ads.md", "new": "073-Reporting-Issues.md", "path": "07_Listings_Quality" },
    { "id": 74, "old": "074-Safety-for-Sellers.md", "new": "074-Listing-Rules-FAQ.md", "path": "07_Listings_Quality" },
    { "id": 75, "old": "075-General-Safety-Guidelines.md", "new": "075-Common-Scams.md", "path": "08_Safety" },
    { "id": 76, "old": "076-Recognizing-Phishing.md", "new": "076-Verifying-Sellers.md", "path": "08_Safety" },
    { "id": 77, "old": "077-Reporting-Suspicious-Activity.md", "new": "077-Safe-Meetings.md", "path": "08_Safety" },
    { "id": 78, "old": "078-Account-Security-Basics.md", "new": "078-Payment-Safety.md", "path": "08_Safety" },
    { "id": 79, "old": "079-Privacy-Policy-Highlights.md", "new": "079-Document-Checks.md", "path": "08_Safety" },
    { "id": 80, "old": "080-Dealing-with-Disputes.md", "new": "080-Red-Flags.md", "path": "08_Safety" },
    { "id": 81, "old": "081-Digital-Trust.md", "new": "081-Reporting-Fraud.md", "path": "08_Safety" },
    { "id": 82, "old": "082-Physical-Safety.md", "new": "082-Privacy-Tips.md", "path": "08_Safety" },
    { "id": 83, "old": "083-Cross-Border-Safety.md", "new": "083-Buyer-Safety.md", "path": "08_Safety" },
    { "id": 84, "old": "084-Cybercrime-Laws-in-UAE.md", "new": "084-Trust-Checklist.md", "path": "08_Safety" },
    { "id": 85, "old": "085-Guides-Glossary-Overview.md", "new": "085-Choosing-a-Car-in-GCC-Climate.md", "path": "09_Guides" },
    { "id": 86, "old": "086-Traffic-Fines-and-Black-Points.md", "new": "086-City-Cars-Guide.md", "path": "09_Guides" },
    { "id": 87, "old": "087-Salik-Toll-Gate-System.md", "new": "087-Long-Trip-Cars.md", "path": "09_Guides" },
    { "id": 88, "old": "088-Public-Parking-Guide.md", "new": "088-Family-Cars.md", "path": "09_Guides" },
    { "id": 89, "old": "089-Vehicle-Testing-Centers.md", "new": "089-SUV-vs-Sedan.md", "path": "09_Guides" },
    { "id": 90, "old": "090-Importing-Cars-to-UAE.md", "new": "090-Electric-Cars-Basics.md", "path": "09_Guides" },
    { "id": 91, "old": "091-Summer-Car-Care-Guide.md", "new": "091-Hybrid-Cars.md", "path": "09_Guides" },
    { "id": 92, "old": "092-Desert-Driving-and-Off-roading.md", "new": "092-Maintenance-Basics.md", "path": "09_Guides" },
    { "id": 93, "old": "093-Glossary-A-E.md", "new": "093-General-FAQ.md", "path": "09_Guides" },
    { "id": 94, "old": "094-Glossary-F-J.md", "new": "094-Buying-FAQ.md", "path": "09_Guides" },
    { "id": 95, "old": "095-Glossary-K-O.md", "new": "095-Renting-FAQ.md", "path": "09_Guides" },
    { "id": 96, "old": "096-Glossary-P-T.md", "new": "096-Plates-FAQ.md", "path": "09_Guides" },
    { "id": 97, "old": "097-Glossary-U-Z.md", "new": "097-Listing-Terms-Glossary.md", "path": "09_Guides" },
    { "id": 98, "old": "098-Car-Body-Types-Explained.md", "new": "098-Rental-Terms-Glossary.md", "path": "09_Guides" },
    { "id": 99, "old": "099-Engine-and-Transmission-Terms.md", "new": "099-Dealer-Terms-Glossary.md", "path": "09_Guides" },
    { "id": 100, "old": "100-The-Ultimate-Buying-Checklist.md", "new": "100-Automotive-Terms-in-GCC.md", "path": "09_Guides" }
  ]
}

BASE_PATH = r"c:/Users/craft/OneDrive/Рабочий стол/TZ50K/wiki_content"

def align_files():
    count = 0
    for item in PLAN["renames"]:
        dir_path = os.path.join(BASE_PATH, item["path"])
        old_file = os.path.join(dir_path, item["old"])
        new_file = os.path.join(dir_path, item["new"])
        
        if os.path.exists(old_file):
            print(f"Renaming {item['old']} -> {item['new']}")
            shutil.move(old_file, new_file)
            count += 1
            
            # Insert a "Migration Marker" in the content so we know to fix it later?
            # Or just rename for now.
            # Let's simple rename first.
        else:
            # Maybe already renamed?
            if os.path.exists(new_file):
                print(f"Already exists: {item['new']}")
            else:
                print(f"MISSING SOURCE: {item['old']}")
    
    print(f"Renamed {count} files.")

if __name__ == "__main__":
    align_files()
