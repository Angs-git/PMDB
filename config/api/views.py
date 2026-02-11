from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt

import pandas as pd
import io
import math

from .models import Customer, Property, UploadedFile
from .utils import detect_column_mapping, normalize_date


# -------------------------------
# Utility: Make data JSON-safe
# -------------------------------
def clean_for_json(obj):
    if isinstance(obj, float) and math.isnan(obj):
        return None
    if isinstance(obj, dict):
        return {k: clean_for_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [clean_for_json(i) for i in obj]
    return obj


# -------------------------------
# Upload File
# -------------------------------
@csrf_exempt
@api_view(['POST'])
@parser_classes([MultiPartParser])
def upload_file(request):
    try:
        file = request.FILES.get('file')
        if not file:
            return Response(
                {'error': 'No file provided'},
                status=status.HTTP_400_BAD_REQUEST
            )

        uploaded_file = UploadedFile.objects.create(
            filename=file.name,
            file=file,
            status='pending'
        )

        df = pd.read_excel(file)
        df = df.where(pd.notnull(df), None)

        uploaded_file.row_count = len(df)
        uploaded_file.save()

        suggested_mapping = detect_column_mapping(df)
        preview_data = clean_for_json(df.head(5).to_dict('records'))

        return Response({
            'file_id': uploaded_file.id,
            'filename': uploaded_file.filename,
            'row_count': uploaded_file.row_count,
            'columns': df.columns.tolist(),
            'suggested_mapping': suggested_mapping,
            'preview': preview_data
        })

    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# -------------------------------
# Process File
# -------------------------------
# Replace the process_file function in api/views.py with this debug version

@csrf_exempt
@api_view(['POST'])
def process_file(request):
    try:
        file_id = request.data.get('file_id')
        mapping = request.data.get('mapping')

        print("\n" + "="*60)
        print("PROCESSING FILE")
        print("="*60)
        print(f"File ID: {file_id}")
        print(f"Mapping received: {mapping}")

        if not file_id or not mapping:
            return Response(
                {'error': 'file_id and mapping required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        uploaded_file = UploadedFile.objects.get(id=file_id)
        uploaded_file.status = 'processing'
        uploaded_file.save()

        df = pd.read_excel(uploaded_file.file.path)
        df = df.where(pd.notnull(df), None)

        print(f"Total rows in file: {len(df)}")
        print(f"Columns in file: {df.columns.tolist()}")

        processed_count = 0
        customers_created = 0
        properties_created = 0

        project_column = mapping.get('project')
        unit_column = mapping.get('unit')
        property_type_column = mapping.get('property_type')
        registration_date_column = mapping.get('registration_date')

        print(f"\nMapped columns:")
        print(f"  project_column: {project_column}")
        print(f"  unit_column: {unit_column}")
        print(f"  property_type_column: {property_type_column}")
        print(f"  registration_date_column: {registration_date_column}")

        # Safety check
        if not project_column or not unit_column:
            print("ERROR: Missing required mappings!")
            return Response(
                {'error': 'Project and Unit mapping required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        print(f"\nStarting to process rows...")
        
        for idx, row in df.iterrows():
            try:
                project = ""
                unit = ""

                # Get project value
                if project_column and project_column in df.columns:
                    value = row[project_column]
                    if value is not None:
                        project = str(value).strip()
                else:
                    print(f"Row {idx}: project_column '{project_column}' NOT IN COLUMNS!")

                # Get unit value
                if unit_column and unit_column in df.columns:
                    value = row[unit_column]
                    if value is not None:
                        unit = str(value).strip()
                else:
                    print(f"Row {idx}: unit_column '{unit_column}' NOT IN COLUMNS!")

                # Debug first 3 rows
                if idx < 3:
                    print(f"\nRow {idx}:")
                    print(f"  project = '{project}'")
                    print(f"  unit = '{unit}'")

                if not project or not unit:
                    if idx < 10:  # Only log first 10 skips
                        print(f"  SKIPPED (empty project or unit)")
                    continue

                property_type = None
                if property_type_column and property_type_column in df.columns:
                    value = row[property_type_column]
                    if value is not None:
                        property_type = str(value).strip()

                registration_date = None
                if registration_date_column and registration_date_column in df.columns:
                    registration_date = normalize_date(row[registration_date_column])

                # Create customer
                customer, created_customer = Customer.objects.get_or_create(
                    customer_id=f"PROJECT_{project}",
                    defaults={
                        "name": project,
                        "phone": None,
                        "email": None,
                        "nationality": None
                    }
                )

                if created_customer:
                    customers_created += 1
                    if customers_created <= 3:
                        print(f"  Created customer: {customer.customer_id}")

                # Create property
                property_obj, created_property = Property.objects.get_or_create(
                    customer=customer,
                    project=project,
                    unit=unit,
                    defaults={
                        "property_type": property_type,
                        "registration_date": registration_date
                    }
                )

                if created_property:
                    properties_created += 1
                    if properties_created <= 3:
                        print(f"  Created property: {project} - {unit}")

                processed_count += 1

            except Exception as row_error:
                print(f"Row {idx} error: {row_error}")
                continue

        print(f"\n" + "="*60)
        print(f"PROCESSING COMPLETE")
        print(f"="*60)
        print(f"Processed: {processed_count}")
        print(f"Customers created: {customers_created}")
        print(f"Properties created: {properties_created}")
        print("="*60 + "\n")

        uploaded_file.status = 'completed'
        uploaded_file.processed_count = processed_count
        uploaded_file.save()

        return Response({
            'status': 'success',
            'processed_count': processed_count,
            'customers_created': customers_created,
            'properties_created': properties_created
        })

    except Exception as e:
        print(f"\nFATAL ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        
        if 'uploaded_file' in locals():
            uploaded_file.status = 'failed'
            uploaded_file.error_message = str(e)
            uploaded_file.save()

        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# -------------------------------
# Get Customers
# -------------------------------
@api_view(['GET'])
def get_customers(request):
    search = request.GET.get('search', '')

    customers = Customer.objects.all()

    if search:
        customers = customers.filter(
            Q(name__icontains=search) |
            Q(customer_id__icontains=search)
        )

    customers = customers.order_by('-created_at')[:100]

    data = []
    for customer in customers:
        data.append({
            'customer_id': customer.customer_id,
            'name': customer.name,
            'property_count': customer.properties.count(),
            'created_at': customer.created_at.isoformat()
        })

    return Response({
        'total': Customer.objects.count(),
        'results': data
    })


# -------------------------------
# Get Properties
# -------------------------------
@api_view(['GET'])
def get_properties(request):
    search = request.GET.get('search', '')

    properties = Property.objects.select_related('customer').all()

    if search:
        properties = properties.filter(
            Q(project__icontains=search) |
            Q(unit__icontains=search)
        )

    properties = properties.order_by('-created_at')[:100]

    data = []
    for prop in properties:
        data.append({
            'id': prop.id,
            'customer_name': prop.customer.name,
            'project': prop.project,
            'unit': prop.unit,
            'property_type': prop.property_type,
            'registration_date': prop.registration_date,
            'created_at': prop.created_at.isoformat()
        })

    return Response({
        'total': Property.objects.count(),
        'results': data
    })


# -------------------------------
# Export Data
# -------------------------------
@api_view(['GET'])
def export_data(request):
    export_type = request.GET.get('type', 'customers')
    output = io.BytesIO()

    with pd.ExcelWriter(output, engine='openpyxl') as writer:

        if export_type in ['customers', 'all']:
            customers = Customer.objects.all().values(
                'customer_id', 'name'
            )
            df_customers = pd.DataFrame(list(customers))
            df_customers.to_excel(writer, sheet_name='Customers', index=False)

        if export_type in ['properties', 'all']:
            properties = Property.objects.select_related('customer').all()
            data = []
            for prop in properties:
                data.append({
                    'Customer': prop.customer.name,
                    'Project': prop.project,
                    'Unit': prop.unit,
                    'Type': prop.property_type,
                    'Registration Date': prop.registration_date
                })
            df_properties = pd.DataFrame(data)
            df_properties.to_excel(writer, sheet_name='Properties', index=False)

    output.seek(0)

    response = HttpResponse(
        output.read(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=PMDB_Export_{export_type}.xlsx'

    return response


# -------------------------------
# Stats
# -------------------------------
@api_view(['GET'])
def stats(request):
    return Response({
        'total_customers': Customer.objects.count(),
        'total_properties': Property.objects.count(),
        'total_uploads': UploadedFile.objects.count()
    })
