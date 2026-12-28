# One example of every story

Taken from `data/test_medium`. IDs are shortened: **the same label in a column means the same phone, SIM or account**. A dash means it appears only once in the group.

## Fraud rings (labelled)

### shared_account: Many people and phones, one bank account

| Time | Name | Born | Pin | Phone | SIM | Account | IFSC | Amount |
|---|---|---|---|---|---|---|---|---|
| 10-31 15:06 | Sachin Patil | 1994-12-23 | 413001 | - | - | **B1** | PUNB0010358 | 3000 |
| 10-31 15:36 | Rani Rathore | 1998-12-13 | 273001 | - | - | **B1** | PUNB0010358 | 15000 |
| 10-31 15:53 | Asif Qureshi | 1993-05-17 | 413001 | - | - | **B1** | PUNB0010358 | 8000 |
| 10-31 16:22 | Gita Verma | 1984-08-04 | 305001 | - | - | **B1** | PUNB0010358 | 50000 |
| 10-31 16:30 | Anjali Gogoi | 1987-05-11 | 781039 | - | - | **B1** | PUNB0010358 | 1000 |
| 11-02 11:47 | Gopal Srivastava | 1991-09-06 | 474001 | - | - | **B1** | PUNB0010358 | 7000 |

### device_farm: One phone (or a few), new SIMs, changed names

| Time | Name | Born | Pin | Phone | SIM | Account | IFSC | Amount |
|---|---|---|---|---|---|---|---|---|
| 11-03 18:19 | Narsh Sharma | 1989-07-30 | 518001 | **P1** | - | - | PUNB0041697 | 3000 |
| 11-03 18:46 | Naresh Sharma | 1989-07-30 | 518001 | **P1** | - | **B1** | ICIC0051437 | 3000 |
| 11-03 19:21 | Naaresh Sharma | 1989-07-29 | 518001 | **P1** | - | - | AIRP0000001 | 8000 |
| 11-05 17:13 | Naresh S | 1989-08-01 | 518001 | **P1** | - | - | SBIN0090089 | 15000 |
| 11-05 17:25 | Sharma Naresh | 1989-07-30 | 518001 | **P1** | - | **B1** | ICIC0051437 | 25000 |

### chain: Each application shares just one thing with the one before

| Time | Name | Born | Pin | Phone | SIM | Account | IFSC | Amount |
|---|---|---|---|---|---|---|---|---|
| 10-19 16:16 | sunita more | 1986-08-27 | 425001 | - | - | **B1** | BARB0042191 | 10000 |
| 10-19 16:31 | Dinesh Verma | 1987-09-25 | 842001 | **P1** | - | **B1** | BARB0042191 | 10000 |
| 10-19 16:50 | Rahul Singh | 1998-03-15 | 845401 | **P1** | - | **B2** | ICIC0067973 | 12000 |
| 10-19 17:00 | Suresh Goud | 1987-12-30 | 518001 | **P2** | - | **B2** | ICIC0067973 | 3000 |
| 10-19 17:14 | Rahul Agarwall | 1993-06-23 | 277001 | **P2** | - | - | IDIB0025528 | 22000 |

### slow_drip: Small pools of phones, SIMs and accounts, mixed over weeks

| Time | Name | Born | Pin | Phone | SIM | Account | IFSC | Amount |
|---|---|---|---|---|---|---|---|---|
| 10-30 17:32 | Bhavesh Solanki | 2000-12-26 | 845401 | - | **S1** | **B1** | PUNB0099084 | 1000 |
| 11-02 12:19 | Arup Halder | 1990-07-27 | 736101 | **P1** | **S1** | **B1** | PUNB0099084 | 5000 |
| 11-05 22:31 | Pooja Saini | 2001-10-17 | 302012 | **P1** | **S1** | **B1** | PUNB0099084 | 12000 |
| 11-09 13:36 | Romen Singh | 2000-03-28 | 793001 | **P1** | **S1** | **B1** | PUNB0099084 | 20000 |

### ghost: No shared phone, SIM or account at all: only branch, similar people and timing

| Time | Name | Born | Pin | Phone | SIM | Account | IFSC | Amount |
|---|---|---|---|---|---|---|---|---|
| 10-14 13:10 | Bikash Hazarikaa | 2000-01-11 | 845401 | - | - | - | IDIB0090010 | 20000 |
| 10-14 13:47 | B. Hazarikaa | 2000-01-11 | 585101 | - | - | - | IDIB0090010 | 5000 |
| 10-16 11:21 | Beekash Hazarikaa | 2000-01-11 | 734001 | - | - | - | IDIB0090010 | 5000 |
| 10-16 11:26 | Hazarikaa Bikash | 2000-01-21 | 221001 | - | - | - | IDIB0090010 | 5000 |
| 10-16 11:33 | Bikash Hazarikaaa | 2000-01-12 | 141001 | - | - | - | IDIB0090010 | 5000 |
| 10-16 12:06 | Bikash Hazarikaaa | 2000-01-11 | 362001 | - | - | - | IDIB0090010 | 5000 |

## Honest lookalikes (not labelled)

### family_phone: A family sharing one phone

| Time | Name | Born | Pin | Phone | SIM | Account | IFSC | Amount |
|---|---|---|---|---|---|---|---|---|
| 09-12 18:48 | KRUPA SHAH | 1980-08-07 | 364001 | **P1** | **S1** | - | CBIN0086163 | 12000 |
| 09-30 09:26 | Bhavna Shah | 1990-11-07 | 364001 | **P1** | **S1** | - | SBIN0007918 | 2000 |
| 10-21 18:45 | Bhavesh Shah | 1990-10-28 | 364001 | **P1** | **S1** | - | IOBA0019723 | 5000 |
| 11-08 14:13 | Daksha Shah | 1991-11-18 | 364001 | **P1** | **S1** | - | KKBK0054690 | 10000 |

### joint_account: A couple with one bank account

| Time | Name | Born | Pin | Phone | SIM | Account | IFSC | Amount |
|---|---|---|---|---|---|---|---|---|
| 09-03 17:10 | Subrata Sarkar | 2003-03-06 | 732101 | - | - | **B1** | SBIN0024924 | 20500 |
| 09-23 23:08 | Milan Sarkar | 2000-12-24 | 732101 | - | - | **B1** | SBIN0024924 | 3000 |

### second_hand_phone: A phone sold to someone else

| Time | Name | Born | Pin | Phone | SIM | Account | IFSC | Amount |
|---|---|---|---|---|---|---|---|---|
| 09-04 19:34 | murugan raja | 1997-11-06 | 625001 | **P1** | - | - | HDFC0041895 | 5000 |
| 09-28 11:20 | Deepa Pandian | 2000-04-08 | 625001 | **P1** | - | - | BKID0049025 | 30000 |

### helper_shop: A shop applying on behalf of real villagers

| Time | Name | Born | Pin | Phone | SIM | Account | IFSC | Amount |
|---|---|---|---|---|---|---|---|---|
| 10-11 12:06 | Vishnu N | 1989-01-11 | 673001 | **P1** | - | - | SBIN0066945 | 8000 |
| 10-17 12:12 | TABASSUM AHMED | 2003-01-01 | 673001 | **P1** | - | - | AIRP0000001 | 3000 |
| 10-17 13:14 | Sindhu M | 2004-08-14 | 673001 | **P1** | - | - | BARB0058511 | 2000 |
| 11-03 09:28 | Sindhu Kumar Joseph | 1974-12-30 | 673001 | **P1** | - | - | SBIN0089247 | 10000 |
| 11-03 16:00 | Athira Mathew | 1986-05-19 | 673001 | **P1** | - | - | FINO0000001 | 5000 |
| 11-09 11:04 | Beeju Menon | 1986-03-19 | 673001 | **P1** | - | - | BARB0058511 | 8000 |

### repeat_applicant: The same honest person applying again

| Time | Name | Born | Pin | Phone | SIM | Account | IFSC | Amount |
|---|---|---|---|---|---|---|---|---|
| 09-02 10:20 | Suresh Raju | 1999-04-27 | 518001 | **P1** | **S1** | **B1** | SBIN0057085 | 10000 |
| 09-27 20:18 | Suresh Raju | 1999-04-27 | 518001 | **P1** | **S1** | **B1** | SBIN0057085 | 1000 |
| 10-23 16:47 | Suresh Raju | 1999-04-27 | 518001 | **P1** | **S1** | **B1** | SBIN0057085 | 2000 |

### camp_day: A sign-up camp: many neighbours on one day

| Time | Name | Born | Pin | Phone | SIM | Account | IFSC | Amount |
|---|---|---|---|---|---|---|---|---|
| 11-21 11:40 | Lakshmi Raja | 1983-07-10 | 627001 | - | - | - | UBIN0086645 | 50000 |
| 11-21 11:40 | Suresh Kumar | 1976-03-06 | 627001 | - | - | - | UBIN0086645 | 9000 |
| 11-21 12:54 | Prabhu Kumar Kumar | 1995-01-01 | 627001 | - | - | - | UBIN0086645 | 5500 |
| 11-21 13:22 | Shabnam Khan | 1995-10-26 | 627001 | - | - | - | UBIN0086645 | 2000 |
| 11-21 14:52 | SENTHIL MURUGAN | 1988-07-20 | 627001 | - | - | - | UBIN0086645 | 10000 |
| 11-21 16:04 | Murugan Pandian | 1977-10-01 | 627001 | - | - | - | UBIN0086645 | 3000 |
| 11-21 16:04 | Uma Krishnan | 1989-08-26 | 627001 | - | - | - | AIRP0000001 | 5000 |
| 11-21 17:00 | Lakshmi Rajan | 2000-12-28 | 627001 | - | - | - | FINO0000001 | 40000 |
