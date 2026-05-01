

    while True:
        print(f"\nProcessing page {page_number}...")
        scroll_to_load_reviews(driver)
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        review_elements = soup.select("#REVIEWS .biGQs._P.pZUbB.KxBGd .JguWG")
        print(f"Found {len(review_elements)} review texts (Page {page_number})")
        
        if not review_elements:
            print("No reviews found. Saving page for debug...")
            with open(f"debug_{restaurant_name}_page_{page_number}.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            break
        
        for i, review_text_elem in enumerate(review_elements):
            try:
                review_id = f"{tripadvisor_id}_{page_number}_{i}"
                if review_id in seen_ids:
                    print(f"Skipping duplicate review ID: {review_id}")
                    continue
                seen_ids.add(review_id)
                
                review_text = review_text_elem.get_text(strip=True)
                
                # Skip if the review is a response from the restaurant team
                if "Dear" in review_text and "Thank you for" in review_text and "The Kitchen Team" in review_text:
                    print(f"Skipping restaurant response review {review_id}")
                    continue
                
                reviewer_name = "Unknown"
                review_date = "Unknown"
                
                review_container = review_text_elem.find_parent("div", class_="_T FKffI bmUTE")
                if review_container:
                    # Extract reviewer name
                    try:
                        name_container = review_container.find_previous("div", class_="QIHsu Zb")
                        if name_container:
                            name_elem = name_container.find("span", class_="biGQs _P fiohW fOtGX")
                            if name_elem and name_elem.find("a"):
                                reviewer_name = name_elem.find("a").get_text(strip=True)
                            else:
                                reviewer_name = "Unknown"
                        print(f"Found reviewer name for {review_id}: {reviewer_name}")
                    except Exception as e:
                        print(f"Review {review_id}: No name found - {str(e)}")
                    
                    # Extract original review date from aVuQn div, excluding DlAxN span
                    try:
                        date_container = review_container.find_previous("div", class_="aVuQn")
                        if date_container:
                            full_date_text = date_container.get_text(strip=True)
                            if '•' in full_date_text:
                                review_date = full_date_text.split('•')[0].strip()
                            else:
                                review_date = full_date_text.strip()
                        print(f"Found review date for {review_id}: {review_date}")
                    except Exception as e:
                        print(f"Review {review_id}: No date found - {str(e)}")
                
                review_data = {
                    "review_id": review_id,
                    "reviewer_name": reviewer_name,
                    "text": review_text,
                    "date": review_date,
                    "tripadvisor_id": tripadvisor_id,
                    "restaurant_name": restaurant_name
                }
                
                print(f"Collected review {len(reviews)+1} ({review_id}): {reviewer_name} - {review_date} - {review_text[:50]}...")
                save_review_to_db(cursor, review_data)
                reviews.append(review_data)
                all_reviews_global.append(review_data)
                
            except Exception as e:
                print(f"Error processing review {review_id} (Page {page_number}): {str(e)}")
        
        if not go_to_next_page(driver, page_number):
            print("No more pages to scrape or pagination failed.")
