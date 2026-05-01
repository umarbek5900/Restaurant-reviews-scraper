
            break
        page_number += 1
    
    return reviews


def save_to_json(reviews, filename):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(reviews, f, indent=4, ensure_ascii=False)
    print(f"Saved {len(reviews)} reviews to {filename}")


def main():
    restaurants = [
        {
            "name": "Zuma Dubai",
            "tripadvisor_id": "d1382620",
            "url": "https://www.tripadvisor.com/Restaurant_Review-g295424-d1382620-Reviews-Zuma_Dubai-Dubai_Emirate_of_Dubai.html"
        },
        {
            "name": "Asia Asia Pier 7",
            "tripadvisor_id": "d6956894",
            "url": "https://www.tripadvisor.com/Restaurant_Review-g295424-d6956894-Reviews-Asia_Asia_Pier_7-Dubai_Emirate_of_Dubai.html"
        }
    ]
    
    proxy = None
    all_reviews = []
    conn, cursor = init_db()
    
    try:
        global driver
        for restaurant in restaurants:
            driver = init_driver(proxy=proxy)
            if driver is None:
                print(f"Skipping {restaurant['name']} due to driver failure.")
                continue
            print(f"\nProcessing {restaurant['name']}{' with proxy ' + proxy if proxy else ''}")
            reviews = scrape_restaurant(
                driver,
                restaurant["url"],
                restaurant["tripadvisor_id"],
                restaurant["name"],
                cursor
            )
            all_reviews.extend(reviews)
            conn.commit()
            print(f"{restaurant['name']} completed - {len(reviews)} reviews collected")
            
            if reviews:
                csv_filename = "two_restaurant_reviews.csv"
                file_exists = os.path.isfile(csv_filename)
                with open(csv_filename, "a", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=["restaurant_name", "reviewer_name", "review_date", "text"])
                    if not file_exists:
                        writer.writeheader()
                    csv_reviews = [
                        {
                            "restaurant_name": r["restaurant_name"],
                            "reviewer_name": r["reviewer_name"],
                            "review_date": r["date"],
                            "text": r["text"]
                        } for r in reviews
                    ]
                    writer.writerows(csv_reviews)
                print(f"Reviews appended to {csv_filename}")
                
                json_filename = f"{restaurant['name'].replace(' ', '_')}_reviews.json"
                save_to_json(reviews, json_filename)
            
            driver.quit()
            print(f"Driver closed for {restaurant['name']}")
            time.sleep(random.uniform(10, 30))
    
        if all_reviews:
            print(f"\nTotal reviews collected: {len(all_reviews)}")
            save_to_json(all_reviews, "all_restaurant_reviews.json")
    
    except Exception as e:
        print(f"Main error: {str(e)}")
    finally:
        if driver is not None:
            driver.quit()
            print("Final driver closed.")
        if 'conn' in locals():
            conn.close()
            print("Database closed.")


if __name__ == "__main__":
    main()
