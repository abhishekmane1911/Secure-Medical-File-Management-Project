#!/bin/bash

# Medical Records & Files API Test Script
# Replace YOUR_ACCESS_TOKEN with actual token from login

TOKEN="YOUR_ACCESS_TOKEN"
BASE_URL="http://127.0.0.1:8000"

echo "=== Medical Records & Files API Testing ==="

# 1. Login to get token
echo "1. Login..."
curl -X POST "$BASE_URL/api/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "doctor@example.com",
    "password": "password123"
  }'

echo -e "\n\n=== File Categories Setup ==="

# 2. Create X-Ray Category
echo "2. Create X-Ray Category..."
curl -X POST "$BASE_URL/api/records/categories/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "X-Ray",
    "description": "X-Ray and radiological images"
  }'

# 3. Create Lab Results Category
echo -e "\n3. Create Lab Results Category..."
curl -X POST "$BASE_URL/api/records/categories/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Lab Results",
    "description": "Blood tests and laboratory reports"
  }'

# 4. Create Prescriptions Category
echo -e "\n4. Create Prescriptions Category..."
curl -X POST "$BASE_URL/api/records/categories/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Prescriptions",
    "description": "Medication prescriptions"
  }'

echo -e "\n\n=== File Tags Setup ==="

# 5. Create Urgent Tag
echo "5. Create Urgent Tag..."
curl -X POST "$BASE_URL/api/records/tags/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Urgent",
    "color": "#dc3545"
  }'

# 6. Create Normal Tag
echo -e "\n6. Create Normal Tag..."
curl -X POST "$BASE_URL/api/records/tags/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Normal",
    "color": "#28a745"
  }'

# 7. Create Follow-up Tag
echo -e "\n7. Create Follow-up Tag..."
curl -X POST "$BASE_URL/api/records/tags/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Follow-up",
    "color": "#ffc107"
  }'

echo -e "\n\n=== List Categories & Tags ==="

# 8. List Categories
echo "8. List Categories..."
curl -X GET "$BASE_URL/api/records/categories/" \
  -H "Authorization: Bearer $TOKEN"

# 9. List Tags
echo -e "\n9. List Tags..."
curl -X GET "$BASE_URL/api/records/tags/" \
  -H "Authorization: Bearer $TOKEN"

echo -e "\n\n=== Medical Records ==="

# 10. Create Medical Record
echo "10. Create Medical Record..."
curl -X POST "$BASE_URL/api/records/records/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 7,
    "visit_date": "2025-11-01T14:30:00Z",
    "diagnosis": "Common cold with mild fever",
    "notes": "Patient reports sore throat and runny nose for 2 days",
    "prescription": "Rest, fluids, paracetamol 500mg twice daily"
  }'

# 11. List Medical Records
echo -e "\n11. List Medical Records..."
curl -X GET "$BASE_URL/api/records/records/" \
  -H "Authorization: Bearer $TOKEN"

echo -e "\n\n=== File Upload Tests ==="

# 12. Upload File with Category & Tags (Replace test.jpg with actual file)
echo "12. Upload File with Category & Tags..."
curl -X POST "$BASE_URL/api/records/files/" \
  -H "Authorization: Bearer $TOKEN" \
  -F "patient_id=7" \
  -F "category_id=1" \
  -F "tag_ids=1" \
  -F "tag_ids=2" \
  -F "description=Chest X-Ray Report" \
  -F "file=@test.jpg"

# 13. Upload File Linked to Medical Record
echo -e "\n13. Upload File Linked to Medical Record..."
curl -X POST "$BASE_URL/api/records/files/" \
  -H "Authorization: Bearer $TOKEN" \
  -F "patient_id=7" \
  -F "medical_record_id=1" \
  -F "category_id=2" \
  -F "tag_ids=2" \
  -F "description=Blood Test Results" \
  -F "file=@test.pdf"

# 14. Upload Multiple Files
echo -e "\n14. Upload Multiple Files..."
curl -X POST "$BASE_URL/api/records/files/" \
  -H "Authorization: Bearer $TOKEN" \
  -F "patient_id=7" \
  -F "medical_record_id=1" \
  -F "category_id=3" \
  -F "tag_ids=1" \
  -F "tag_ids=3" \
  -F "description=Prescription Documents" \
  -F "files=@test1.pdf" \
  -F "files=@test2.pdf"

echo -e "\n\n=== File Retrieval Tests ==="

# 15. List All Files
echo "15. List All Files..."
curl -X GET "$BASE_URL/api/records/files/" \
  -H "Authorization: Bearer $TOKEN"

# 16. Get Specific User's Files
echo -e "\n16. Get User's Files..."
curl -X GET "$BASE_URL/api/records/files/user/7/" \
  -H "Authorization: Bearer $TOKEN"

# 17. Get Specific File Details
echo -e "\n17. Get File Details..."
curl -X GET "$BASE_URL/api/records/files/1/" \
  -H "Authorization: Bearer $TOKEN"

echo -e "\n\n=== Update Tests ==="

# 18. Update Medical Record
echo "18. Update Medical Record..."
curl -X PUT "$BASE_URL/api/records/records/1/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 7,
    "visit_date": "2025-11-01T14:30:00Z",
    "diagnosis": "Updated: Common cold - improving",
    "notes": "Patient feeling better",
    "prescription": "Continue rest, reduce medication"
  }'

echo -e "\n\n=== Error Testing ==="

# 19. Test Invalid Patient ID
echo "19. Test Invalid Patient ID..."
curl -X POST "$BASE_URL/api/records/files/" \
  -H "Authorization: Bearer $TOKEN" \
  -F "patient_id=999" \
  -F "description=Should Fail" \
  -F "file=@test.jpg"

# 20. Test Invalid Category
echo -e "\n20. Test Invalid Category..."
curl -X POST "$BASE_URL/api/records/files/" \
  -H "Authorization: Bearer $TOKEN" \
  -F "patient_id=7" \
  -F "category_id=999" \
  -F "description=Should Fail" \
  -F "file=@test.jpg"

echo -e "\n\n=== Testing Complete ==="