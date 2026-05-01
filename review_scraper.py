

def scroll_to_load_reviews(driver):
    print("Scrolling to load reviews...")
    last_height = driver.execute_script("return document.body.scrollHeight")
    max_attempts = 5
    no_change_count = 0
    while no_change_count < max_attempts:
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(random.uniform(4, 7))
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            no_change_count += 1
            print(f"No new reviews loaded, retrying ({no_change_count}/{max_attempts})...")
        else:
            no_change_count = 0
            print("More reviews loaded...")
        last_height = new_height
    print("Scrolling done.")


def go_to_next_page(driver, current_page):
    try:
        next_button = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, "//a[@data-smoke-attr='pagination-next-arrow']"))
        )
        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", next_button)
        time.sleep(random.uniform(1, 2))
        is_displayed = next_button.is_displayed()
        is_enabled = next_button.is_enabled()
        print(f"Attempting to go to page {current_page + 1}... Button visible: {is_displayed}, Enabled: {is_enabled}")
        driver.execute_script("arguments[0].click();", next_button)
        time.sleep(random.uniform(3, 6))
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.ID, "REVIEWS")))
        print(f"Page {current_page + 1} loaded successfully.")
        return True
    except Exception as e:
        print(f"Failed to go to next page (Page {current_page + 1}): {str(e)}")
        return False


def scrape_restaurant(driver, url, tripadvisor_id, restaurant_name, cursor):
    reviews = []
    seen_ids = set()
    page_number = 1
    
    print(f"\nCollecting reviews for {restaurant_name}...")
    driver.get(url)
    time.sleep(random.uniform(5, 8))
    
    try:
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.ID, "REVIEWS")))
        print("Review section loaded successfully.")
    except Exception as e:
        print(f"Failed to load review section: {str(e)}")
        with open(f"debug_{restaurant_name}_load_failure.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        return reviews
