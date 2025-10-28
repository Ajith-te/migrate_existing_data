
Null Value Removal Script -- remove_null_value.py
This script is designed to clean up specific fields in a dataset by replacing null values with either an empty string "" or a hyphen "-".

Fields to Clean ---
agcode pincode mobileno1 email1 districtid
for example null Fields  ( agcode --- "", agcode --- "-" )

----------------------------------------------------------------------------------------------------------------------------------------
"Finvesta_user"

new key collection                    old key


first_name                  ---     cspname
aadhar_number               ---     aadhaarno
pan_number                  ---     pancard
mobile_number               ---     mobileno1
dob                         ---     dateofbirth
email_address               ---     email1
father_name                 ---     fathername
gender                      ---     gender
home_address                ---     address1  +  address2
home_pincode                ---     pincode
(
home_state
home_sub_district           ---     districtid and pincode (go Master_Pincode coolection and get the to  home_state home_sub_district home_district
home_district 
)
retail_address              ---     kiosklocation + kioskgrampanchayat
retail_district             ---     kioskdistrict
retail_sub_district         ---     kiosksubdist
retail_pincode              ---     kioskpincode
retail_village              ---     kioskvillage  + kioskcity
census_village_code         ---     kioskvillagecode
csp_id                      ---     cspid
user_code                   ---     agcode

payment  --- {
    total_amount                    ---  totalamount
    invoice_url                     ---  Transactionsnapurl
    sign_on_amount                  ---  signonamount
    sign_on_2nd_installment_status  ---  paymentreceived_yn
    }

----------------------------------------------------------------------------------------------------------------------------------------
"Finvesta_user_details"


input the data "Finvesta_user" --- {
                        first_name  
                        aadhar_number
                        pan_number
                        mobile_number
                        dob
                        email_address
                        father_name
                        gender
                        home_address
                        home_state
                        home_sub_district
                        home_district 
                        home_pincode
                        retail_address
                        retail_district
                        retail_sub_district
                        retail_pincode              
                        retail_village
                        user_code
                        census_village_code
                        user_id As(_id)
}

latitude                 --- latitude
longitude                --- longitude
legal_guardian_name      --- LegalGuardian
mobile_number2           --- mobileno1
mobile_number3           --- mobileno2
pan_name                 --- NameasPan
nationality              --- Nationality
qualification            --- Qualification
region                   --- Region
ssa_name                 --- kioskssaname
saving_acc_number        --- cspbankaccountno
saving_ifsc_code         --- cspbankifsccode
saving_acc_holder_name   --- cspbankaccountname
saving_bank_name         --- cspbankname
marital_status           --- Maritalstatus
shg_member               --- shg_member
rejectreason_ops         --- rejectreason_ops
relation_csp             --- relationwithcsp
police_verification_recieve --- policeverification_yn
police_verification_date ---  PoliceverificationDate  
population_category      --- populationcategory
population_covered       --- populationcovered
iibf_certificate_number  --- CertificateNo
iibf_status              --- IIBFCertificate
iibf_date                --- IibfDate
handicap                 --- Handicap
fi_Service               --- FIcategory
circle_name              --- bankcircle
zone_code                --- bankzone
bank_region_office       --- bankregionoffice
affidavit_file_bank_status --- affidavit_yn
zone_name                --- circlezoname
cir_file_bank            --- CirReport
area_name                --- Areaname
uin_no                   --- uinno
bill_pay_mobile          --- billpaymobno


-------------------------------------------------------------------------------------------------------------------------------------------

"finvesta_users_kiosk"


input the data "Finvesta_user" --- {
                        first_name  
                        mobile_number
                        email_address
                        retail_address
                        retail_district
                        retail_sub_district
                        retail_pincode
                        retail_village
                        census_village_code
                        user_id As(_id)
}
  
branch_code          ---  linkbrcode    
branch_name          ---  linkbrname
Latitude             ---  latitude
Longitude            ---  longitude
ssa_name             ---  kioskssaname
csp_code             ---  cspcode
csp_type             ---  CspType



--------------------------------------------------------------------------------------------------------------------------

"finvesta_users_product"            (csp - pending)



input the data "Finvesta_user" --- {
                        user_id As(_id)
}

ops_kyc_approve_status    ---  DocumentStatusOps
tm_kyc_approve_status     ---  DocumentStatussales
ops_kyc_approve_status    ---  approvedby_ops
ops_kyc_approve_status    ---  approveddate_ops    
tm_kyc_upload_status      ---  approvedby_wealthmgr
tm_kyc_upload_status_date ---  approveddate_wealthmgr
rejectreason_ops          ---  rejectreason_ops
rejectreason_tm           ---  rejectreason_wealthmgr
csp_code                  ---  cspcode
csp_type                  ---  CspType
csp_code_details    --- {
        csp_code_add_by         ---  createdby
        csp_code_added_time     ---  createddate
}

----------------------------------------------------------------------------------------------------------------------------------
csp_code (A)


input the data "Finvesta_user" --- {
                agent_name   ---    first_name  
                agent_code   ---    user_code
                user_id      ---    user_id As(_id)
            }

            "currentcspstatus": "A",

csp_code                  ---  cspcode
csp_type                  ---  CspType
'bank_name'                 : document.get('cspbankname'),
csp_code_status           ---  cspstatus
csp_code_activation_date  ---  CodeActivationDate
activation_remarks        ---  ActivationRemark
od_account_number         ---  odaccountno
od_ifsc_code              ---  odifsccode
finvesta_users_product_id ---  createddate
csp_code_creation_date    ---  createdby
csp_agreement_details     ---  {
                                 'csp_onlinea_greement_y/n' : csponlineagreement_yn 
                                 'csp_agreement_completed_date'   : CspAgrmtcompletedDate 
                                 'csp_agreement_date' : CspagreementDate 
                                }
terminal_mappind_date     ---  termmappingdate (if  chenge True -- terminal_mapping --)


------------------------------------------------------------------------------------------------------------------------------------------


-- DB url   convert to url same to s3 link

DB url = ~\CSPDocFiles\AJEET KUMAR_27185\316842319434.pdf 
S3 url = E/CSPDB Files/CSPDocFiles/AJEET KUMAR_27185/316842319434.pdf

{
  "doctypeid": 1, "doctypename": "Application Form"
  "doctypeid": 2, "doctypename": "Address Proof"
  "doctypeid": 3, "doctypename": "Id Proof"
  "doctypeid": 5,"doctypename": "Police Verification"   ----   police_verification_file
  "doctypeid": 6,"doctypename": "Passport Size Photo"
  "doctypeid": 7,"doctypename": "Cancel Cheque/Bank Passbook for Payment"
  "doctypeid": 8,"doctypename": "Payment Verification"
  "doctypeid": 10,"doctypename": "Agreement Copy"
  "doctypeid": 11,"doctypename": "Request Letter to BM BY CSP(Conversion)"
  "doctypeid": 12,"doctypename": "Undertaking Letter to FIA By CSP(Conversion)"
  "doctypeid": 13,"doctypename": "Change Mobile & Email ID request"
  "doctypeid": 14,"doctypename": "CIBIL Report"
  "doctypeid": 15,"doctypename": "Due Diligence Report By BM"
  "doctypeid": 16,"doctypename": "Bank A/c. Change Request"
  "doctypeid": 17,"doctypename": "Internal Approved Mail"
  "doctypeid": 18,"doctypename": "Declaration – Signature, Dual Name, Vernacular"
  "doctypeid": 19,"doctypename": "PMT – Agent on-boarding form"
  "doctypeid": 20,"doctypename": "Other"
  "doctypeid": 21,"doctypename": "IIBF BC/BF Certificate"
  "doctypeid": 22,"doctypename": "IIBF DRA Certificate"
  "doctypeid": 23,"doctypename": "Resignation Letter"
  "doctypeid": 24,"doctypename": "Affidavit 100 for FNF"
  "doctypeid": 25,"doctypename": "Comfort/Engagement/Authorization Letter"
}

-----------------------------------------------------------------------------------------------------------------------------------------------
File
1...
----------------------
retail_village = kioskvillage


2....
--------------------------
kiosknonssaname
homesubdist
IIBFTraining
IIBFType
subdistrict
csphomeaddress

3....
----------------------------
activationcomplete_yn
appformreceived_yn
formcomplete_yn
fidmode
incompleteformremarks
fiddeliever_yn


4.
------------------------
kioskdistrict
kioskvillage
kiosksubdist
kioskcity
kioskcitycode


5.
---------------------------
brandingstate
brandingdistrict
brandingsubdistrict
brandingpincode



.6_agent_payment
----------------
affidavit_yn
brandpayment_yn
paymentreceived_yn
totalamount
signonamount
fidamount
etopamount
etoppaiddate
fidpaymentreceived
Transactionsnapurl

