"""Fixed facts the generator draws from: towns, names, banks, amounts, festivals.

Nothing here is personal data. Names are common first names and surnames combined at random.
Sources and guesses are listed in ASSUMPTIONS.md.
"""

# (pin code, town, name region, weight). Every pin was checked against the public India Post lookup.
PLACES = [
    ("781001", "Guwahati", "assam", 3), ("781039", "North Guwahati", "assam", 2), ("785001", "Jorhat", "assam", 2),
    ("786001", "Dibrugarh", "assam", 2), ("788001", "Silchar", "bengal", 2), ("784001", "Tezpur", "assam", 2),
    ("782001", "Nagaon", "assam", 2), ("786125", "Tinsukia", "assam", 1), ("781301", "Barpeta", "assam", 1),
    ("783380", "Bongaigaon", "assam", 1), ("793001", "Shillong", "northeast", 1), ("795001", "Imphal", "northeast", 1),
    ("799001", "Agartala", "bengal", 1),
    ("845401", "Motihari", "north", 2), ("842001", "Muzaffarpur", "north", 3), ("823001", "Gaya", "north", 3),
    ("812001", "Bhagalpur", "north", 2), ("846004", "Darbhanga", "north", 2), ("854301", "Purnia", "north", 2),
    ("841226", "Siwan", "north", 2), ("826001", "Dhanbad", "north", 2), ("814112", "Deoghar", "north", 1),
    ("825301", "Hazaribagh", "north", 1),
    ("226010", "Lucknow", "north", 3), ("221001", "Varanasi", "north", 3), ("273001", "Gorakhpur", "north", 3),
    ("243001", "Bareilly", "north", 2), ("284001", "Jhansi", "north", 2), ("277001", "Ballia", "north", 1),
    ("276001", "Azamgarh", "north", 2),
    ("734001", "Siliguri", "bengal", 3), ("732101", "Malda", "bengal", 2), ("713301", "Asansol", "bengal", 2),
    ("736101", "Cooch Behar", "bengal", 1),
    ("760001", "Berhampur", "odisha", 2), ("768001", "Sambalpur", "odisha", 2), ("756001", "Balasore", "odisha", 2),
    ("302012", "Jaipur", "north", 3), ("324001", "Kota", "north", 2), ("305001", "Ajmer", "north", 2),
    ("334001", "Bikaner", "north", 1), ("332001", "Sikar", "north", 1),
    ("474001", "Gwalior", "north", 2), ("486001", "Rewa", "north", 1), ("470001", "Sagar", "north", 1),
    ("485001", "Satna", "north", 1),
    ("422001", "Nashik", "maharashtra", 3), ("413001", "Solapur", "maharashtra", 2),
    ("413512", "Latur", "maharashtra", 2), ("425001", "Jalgaon", "maharashtra", 2),
    ("431601", "Nanded", "maharashtra", 2),
    ("360001", "Rajkot", "gujarat", 3), ("364001", "Bhavnagar", "gujarat", 2), ("362001", "Junagadh", "gujarat", 1),
    ("506002", "Warangal", "telugu", 2), ("503001", "Nizamabad", "telugu", 2), ("522002", "Guntur", "telugu", 2),
    ("518001", "Kurnool", "telugu", 2),
    ("580020", "Hubballi", "kannada", 2), ("585101", "Kalaburagi", "kannada", 2), ("577001", "Davanagere", "kannada", 2),
    ("625001", "Madurai", "tamil", 3), ("636001", "Salem", "tamil", 2), ("627001", "Tirunelveli", "tamil", 2),
    ("638001", "Erode", "tamil", 2),
    ("673001", "Kozhikode", "kerala", 2), ("691001", "Kollam", "kerala", 1),
    ("141001", "Ludhiana", "punjab", 2), ("151001", "Bathinda", "punjab", 1), ("125001", "Hisar", "north", 1),
]

# region -> (male first names, female first names, surnames), most common first.
_N = {
    "north": (
        "Rahul Amit Sanjay Ravi Suresh Ramesh Vikash Rajesh Deepak Manoj Ajay Pankaj Santosh Sunil Rakesh Vijay "
        "Ashok Dinesh Mukesh Anil Sandeep Rohit Arvind Shyam Gopal Nitish Abhishek Kundan Chandan Brijesh",
        "Sunita Pooja Priya Anita Rekha Neha Kiran Sangeeta Mamta Suman Geeta Seema Ritu Kavita Savita Asha "
        "Rani Nisha Babita Preeti Shanti Khushboo Jyoti Archana Manju Vandana Kajal Soni Urmila Sarita",
        "Kumar Singh Yadav Sharma Gupta Verma Prasad Mishra Pandey Tiwari Paswan Sah Chauhan Rajput Maurya "
        "Thakur Jha Meena Saini Patel Choudhary Ram Dubey Srivastava Kushwaha Mahto Agarwal Rathore"),
    "assam": (
        "Bikash Dipankar Pranjal Rajib Mridul Hemanta Nayan Partha Jiten Bhaskar Manash Diganta Ranjan Kamal "
        "Utpal Pallab Simanta Debojit Anup Gautam",
        "Rupali Anjali Jonali Mousumi Barnali Pompi Dipali Rashmi Kabita Nabanita Junmoni Gitanjali Bonti "
        "Himakshi Purabi Rina Lakhimi Minakshi Swapna Pallabi",
        "Das Kalita Bora Saikia Baruah Deka Gogoi Sarma Hazarika Nath Boro Talukdar Medhi Phukan Dutta Rajbongshi "
        "Chutia Basumatary Bhuyan Konwar"),
    "bengal": (
        "Subrata Sourav Tapan Biswajit Prasenjit Sujit Arup Debashis Raju Sanjib Kartik Amal Swapan Sukanta "
        "Bapi Tanmoy Joydeep Milan",
        "Mita Soma Rupa Tumpa Sima Moumita Priyanka Ruma Shampa Kakali Payel Sutapa Rina Mithu Puja Dipa "
        "Arpita Sampa",
        "Das Roy Mondal Ghosh Saha Sarkar Biswas Dey Paul Barman Debnath Chakraborty Banerjee Halder Pal Majumdar "
        "Shil Bhowmik"),
    "odisha": (
        "Prakash Santosh Bijay Manoranjan Rabi Sarat Jagannath Ranjit Tapas Saroj Pradeep Bibhuti Subash Chitta",
        "Sasmita Lipika Mamata Puspa Sabita Itishree Pramila Minati Jyotsna Rasmita Swati Banita Kuni Lopa",
        "Sahoo Behera Nayak Pradhan Mohanty Das Swain Jena Panda Patra Rout Mishra Sethi Parida Barik Biswal"),
    "maharashtra": (
        "Sachin Ganesh Santosh Nilesh Mahesh Prashant Vishal Kiran Amol Yogesh Rahul Datta Sagar Akash Pravin Umesh",
        "Sunita Vaishali Manisha Swati Ashwini Pallavi Archana Sangita Rupali Jyoti Shital Kavita Rohini Varsha",
        "Patil Jadhav Shinde Pawar Kamble More Gaikwad Kale Deshmukh Chavan Kulkarni Mane Bhosale Sonawane Wagh"),
    "gujarat": (
        "Jignesh Hardik Bhavesh Nilesh Mehul Ketan Chirag Paresh Vipul Dharmesh Jayesh Kalpesh Mitesh Raju",
        "Hetal Komal Daksha Bhavna Nisha Jagruti Kinjal Payal Rekha Varsha Asha Krupa Dipti Sejal",
        "Patel Solanki Parmar Chauhan Makwana Vaghela Shah Joshi Rathod Gohil Desai Trivedi Zala Dave"),
    "telugu": (
        "Srinivas Venkatesh Ramesh Raju Naresh Mahesh Kiran Suresh Ravi Praveen Nagaraju Anil Sai Rajesh Chandu",
        "Lakshmi Swathi Sravani Padma Anitha Sunitha Kavitha Jyothi Mounika Bhavani Sandhya Radha Rani Divya",
        "Reddy Rao Naidu Goud Yadav Chowdary Raju Varma Naik Babu Sharma Prasad Kumar Chary"),
    "kannada": (
        "Manjunath Basavaraj Ravi Nagaraj Mallikarjun Santosh Prakash Shivu Kiran Raghavendra Girish Mahantesh Anand",
        "Lakshmi Savitha Rekha Shobha Kavitha Geetha Asha Pooja Roopa Vidya Sudha Netra Bhagya",
        "Patil Hiremath Kulkarni Gowda Naik Shetty Pujar Desai Biradar Kumar Angadi Joshi Rathod Badiger"),
    "tamil": (
        "Murugan Senthil Karthik Prabhu Saravanan Kumar Arun Vignesh Mani Selvam Rajesh Bala Dinesh Suresh Ganesan",
        "Lakshmi Priya Selvi Kavitha Meena Revathi Vijaya Anitha Divya Uma Devi Deepa Sathya Malathi",
        "Kumar Murugan Raja Selvam Krishnan Pandian Rajan Subramanian Mani Natarajan Arumugam Velu Perumal Ganesan"),
    "kerala": (
        "Sajith Anoop Biju Rajesh Vineeth Manoj Shyam Sreejith Arun Jithin Vishnu Suresh",
        "Sreeja Bindu Remya Sindhu Athira Divya Asha Smitha Lekha Anju Reshma Jisha",
        "Nair Menon Pillai Kurup Nambiar Thomas Joseph Varghese Das Kumar Mathew George"),
    "punjab": (
        "Gurpreet Harpreet Manpreet Jaspreet Sukhdev Balwinder Kuldeep Lakhwinder Amandeep Gurdeep Ravi Satnam",
        "Simran Manjit Kulwinder Harjit Rajwinder Navdeep Parminder Jasvir Amarjit Sukhpreet Kiran Baljit",
        "Singh Kaur Sandhu Gill Sidhu Dhillon Sharma Kumar Brar Grewal Bansal Arora"),
    "northeast": (
        "Banri Kitbok Pynshngain Ibomcha Tomba Ningthem Bah Premjit Rakesh Romen",
        "Daphi Ibemhal Sanatombi Memcha Rilang Ibasuk Bembem Linthoi Rita Mary",
        "Singh Devi Marak Sangma Lyngdoh Khongwir Nongrum Meitei Sharma Kharkongor"),
    "muslim": (
        "Imran Md Rafiq Irfan Salim Aslam Asif Javed Nasir Shahid Farhan Wasim Arif Sajid Akram Faizan",
        "Fatima Shabnam Rukhsar Nasreen Ayesha Rubina Salma Yasmin Parveen Sabina Zeenat Afsana Tabassum",
        "Khan Ansari Ali Sheikh Ahmed Hussain Alam Siddiqui Qureshi Rahman Islam Mansuri Laskar Pathan"),
}
NAMES = {k: tuple(part.split() for part in v) for k, v in _N.items()}
MUSLIM_SHARE = 0.14

# Real four-letter bank codes with a rough popularity weight. Branch numbers are invented per world.
BANKS = [("SBIN", 24), ("PUNB", 11), ("BARB", 9), ("CNRB", 8), ("UBIN", 8), ("BKID", 6), ("IDIB", 6), ("CBIN", 5),
         ("HDFC", 7), ("ICIC", 6), ("UTIB", 5), ("KKBK", 3), ("UCBA", 3), ("IOBA", 3), ("BDBL", 3), ("INDB", 2),
         ("IDFB", 2), ("FDRL", 1), ("AUBL", 1), ("MAHB", 2)]

# Payments banks: huge numbers of unrelated honest customers share one national IFSC.
NATIONAL_IFSC = [("AIRP0000001", 5), ("IPOS0000001", 4), ("FINO0000001", 2), ("JIOP0000001", 1)]

AMOUNTS = [(1000, 9), (2000, 12), (3000, 12), (5000, 18), (7000, 4), (8000, 8), (10000, 14), (12000, 3), (15000, 7),
           (20000, 6), (25000, 3), (30000, 2), (40000, 1), (50000, 2)]

# Relative number of applications in each hour of the day, 0h to 23h.
HOURS = [2, 1, 1, 1, 1, 2, 4, 7, 10, 13, 16, 17, 15, 14, 13, 13, 14, 15, 17, 19, 19, 16, 10, 5]

# Demand rises in the ten days before each of these.
FESTIVALS = ["2026-10-20", "2026-11-08"]  # Dussehra, Diwali
