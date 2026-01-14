"""A Google Cloud Python Pulumi program"""

import pulumi
from pulumi_gcp import storage, serviceaccount, projects

# Get the GCP project from config
config = pulumi.Config()
gcp_project = config.get('gcp:project')

# Create a service account for storage operations
storage_sa = serviceaccount.Account('storage-service-account',
    account_id='storage-sa',
    display_name='Storage Service Account'
)

# Create a GCP Storage Bucket with versioning enabled
bucket = storage.Bucket('my-bucket',
    location="US",
    versioning=storage.BucketVersioningArgs(enabled=True)
)

# Create another bucket for public static content
public_bucket = storage.Bucket('public-bucket',
    location="US",
    website=storage.BucketWebsiteArgs(
        main_page_suffix="index.html",
        not_found_page="404.html"
    )
)

# Make the public bucket publicly readable
public_bucket_iam = storage.BucketIAMBinding('public-bucket-iam',
    bucket=public_bucket.name,
    role='roles/storage.objectViewer',
    members=['allUsers']
)

# Upload an example object to the bucket
bucket_object = storage.BucketObject('example-object',
    bucket=bucket.name,
    source=pulumi.FileAsset('example.txt')
)

# Create a lifecycle rule for the bucket (delete objects after 30 days)
lifecycle_rule = storage.BucketLifecycleRuleArgs(
    action=storage.BucketLifecycleRuleActionArgs(
        type='Delete'
    ),
    condition=storage.BucketLifecycleRuleConditionArgs(
        age=30
    )
)

bucket_with_lifecycle = storage.Bucket('lifecycle-bucket',
    location="US",
    lifecycle_rules=[lifecycle_rule]
)

# Export the DNS names of the buckets and service account email
pulumi.export('bucket_name', bucket.url)
pulumi.export('public_bucket_name', public_bucket.url)
pulumi.export('lifecycle_bucket_name', bucket_with_lifecycle.url)
pulumi.export('service_account_email', storage_sa.email)
pulumi.export('bucket_object_name', bucket_object.name)
