from django.db import models
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import date

class ServiceProvider(models.Model):
    provider_id = models.AutoField(primary_key=True)
    company_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    contact = models.CharField(max_length=20)
    address = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return self.name


class Policies(models.Model):
    policy_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    provider = models.ForeignKey(ServiceProvider, on_delete=models.CASCADE)
    coverage_amount = models.DecimalField(max_digits=12, decimal_places=2)
    premium_amount = models.DecimalField(max_digits=12, decimal_places=2)
    period = models.CharField(max_length=50)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name

class Client(models.Model):
    client_id = models.CharField(max_length=30, unique=True)

    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]

    insurance_policy = [
        ('Health Basic Cover', 'Health Basic Cover'),
        ('Health Comprehensive Cover', 'Health Comprehensive Cover'),
        ('Life Family Plan', 'Life Family Plan'),
        ('Motor Third-Party', 'Motor Third-Party'),
        ('Motor Comprehensive', 'Motor Comprehensive'),
        ('Property Fire Cover', 'Property Fire Cover'),
        ('Accident Protection Plus', 'Accident Protection Plus'),
        ('Travel Insurance Standard', 'Travel Insurance Standard'),
        ('Home Protection Plan', 'Home Protection Plan'),
        ('Business Risk Policy', 'Business Risk Policy'),
    ]
    name = models.CharField(max_length=100)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    phone_number = models.CharField(max_length=15, unique=True)
    email = models.EmailField(unique=True)
    address = models.CharField(max_length=255)
    insurance_policy = models.CharField(max_length=100, choices=insurance_policy)
    date_of_birth = models.DateField(null=True, blank=True)
    coverage_amount = models.DecimalField(
    max_digits=12,
    decimal_places=2, 
    null=True,
    blank=True,
    help_text="Total insured amount (UGX)"
)
    effective_date = models.DateField()
    expiry_date = models.DateField()
    nationality = models.CharField(max_length=50, default='Ugandan')



    @classmethod
    def get_member_growth(cls):
        """Return [(year, count)] for last 5 years"""
        today = date.today()
        start_year = today.year - 4
        data = []
        for year in range(start_year, today.year + 1):
            count = cls.objects.filter(start_date__year=year).count()
            data.append([year, count])
        return data

    @classmethod
    def get_age_demographics(cls):
        """Return [{'name': '25-34 y/o', 'value': 35}, ...]"""
        from datetime import date
        today = date.today()
        clients = cls.objects.filter(date_of_birth__isnull=False)
        groups = {'18-24': 0, '25-34': 0, '35-44': 0, '45-54': 0, '55+': 0}

        for client in clients:
            age = today.year - client.date_of_birth.year
            if age < 18:
                continue
            elif age <= 24:
                groups['18-24'] += 1
            elif age <= 34:
                groups['25-34'] += 1
            elif age <= 44:
                groups['35-44'] += 1
            elif age <= 54:
                groups['45-54'] += 1
            else:
                groups['55+'] += 1

        return [
            {'name': f'{k} y/o', 'value': v} for k, v in groups.items() if v > 0
        ]

    @classmethod
    def get_insurance_demand(cls):
        """Total coverage amount per insurance type"""
        data = cls.objects.values('insurance_policy').annotate(
            demand=Sum('coverage_amount')  # Now works!
        ).order_by('insurance_policy')

        return [
            {
                'name': item['insurance_policy'].replace(' Insurance', ''),
                'demand': float(item['demand'] or 0)
            }
            for item in data
               ]

    @classmethod
    def get_location_growth(cls):
        """Extract region from address and compute %"""
        regions = ['Kampala', 'Wakiso', 'Jinja', 'Gulu', 'Mbarara']
        total = cls.objects.count()
        if total == 0:
                return []

        region_counts = {r: 0 for r in regions}
        for client in cls.objects.all():
            addr = client.address.lower()
            for region in regions:
                if region.lower() in addr:
                    region_counts[region] += 1
                    break

        return [
            {
                'region': region,
                'growth': round((count / total * 100), 1)
            }
            for region, count in region_counts.items() if count > 0
        ]


def __str__(self):
       return f"{self.client_id} - {self.name}"


class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField(null=True, blank=True)
    date_sent = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.date_sent.strftime('%Y-%m-%d %H:%M')}"

    def __str__(self):
        return f"{self.name} - {self.email}"



class PaymentRecord(models.Model):
    payment_id = models.AutoField(primary_key=True)
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    policy = models.ForeignKey(Policies, on_delete=models.CASCADE)
    payment_date = models.DateField(auto_now_add=True)
    payment_amount = models.DecimalField(max_digits=12, decimal_places=2)
    
    PAYMENT_METHODS = [
        ('Cash', 'Cash'),
        ('Mobile Money', 'Mobile Money'),
        ('Bank Transfer', 'Bank Transfer'),
        ('Card', 'Card Payment'),
    ]
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)

    def __str__(self):
        return f"{self.client.name} - {self.payment_amount} UGX"




class Claim(models.Model):
    claim_id = models.AutoField(primary_key=True)
    client = models.ForeignKey(Client, on_delete=models.CASCADE)
    policy = models.ForeignKey(Policies, on_delete=models.CASCADE)
    claim_amount = models.DecimalField(max_digits=12, decimal_places=2)
    claim_date = models.DateField(auto_now_add=True)
    description = models.TextField(null=True, blank=True)

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')

    def __str__(self):
        return f"Claim {self.claim_id} - {self.client.name}"

def save(self, *args, **kwargs):
    today = date.today()

    policy_start = self.client.effective_date
    policy_end = self.client.expiry_date

    # 1️⃣ Policy expired → reject automatically
    if today > policy_end:
        self.status = "Rejected"

    else:
        # Months active
        months_active = (today.year - policy_start.year) * 12 + (today.month - policy_start.month)

        expected_payment = months_active * self.policy.premium_amount

        # Total payments client made
        actual_paid = PaymentRecord.objects.filter(
            client=self.client,
            policy=self.policy
        ).aggregate(total=Sum("payment_amount"))["total"] or 0

        # Decision
        if actual_paid >= expected_payment:
            self.status = "Approved"
        elif actual_paid > 0:
            self.status = "Pending"
        else:
            self.status = "Rejected"

    super().save(*args, **kwargs)


        
    