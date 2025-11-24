"""
Django management command to seed sample data for products
Run with: python manage.py seed_data
"""
import os
from io import BytesIO
from PIL import Image
from django.core.management.base import BaseCommand
from django.core.files.uploadedfile import SimpleUploadedFile
from django.conf import settings
from django.utils.text import slugify
from decimal import Decimal
from product.models import Category, Product, ProductImage


class Command(BaseCommand):
    help = 'Seeds the database with sample categories and products for fresh chakki atta'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )
        parser.add_argument(
            '--images-dir',
            type=str,
            default=None,
            help='Path to directory containing product images (optional). Images should be named like: product-slug_1.jpg, product-slug_2.jpg, etc.',
        )
        parser.add_argument(
            '--use-placeholders',
            action='store_true',
            help='Generate placeholder images instead of using real images (default behavior)',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write(self.style.WARNING('Clearing existing data...'))
            
            # Delete image files from media folder before deleting database records
            product_images = ProductImage.objects.all()
            for img in product_images:
                if img.image:
                    try:
                        img_path = img.image.path
                        if os.path.exists(img_path):
                            os.remove(img_path)
                    except Exception as e:
                        # File might already be deleted or path issue
                        pass
            
            # Delete database records
            ProductImage.objects.all().delete()
            Product.objects.all().delete()
            Category.objects.all().delete()
            
            # Also clean up the products directory in media folder
            products_media_dir = os.path.join(settings.MEDIA_ROOT, 'products')
            if os.path.exists(products_media_dir):
                try:
                    # Remove all files in products directory
                    for filename in os.listdir(products_media_dir):
                        file_path = os.path.join(products_media_dir, filename)
                        try:
                            if os.path.isfile(file_path):
                                os.remove(file_path)
                        except Exception as e:
                            pass
                    self.stdout.write(self.style.SUCCESS('✓ Old product images deleted from media folder'))
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f'⚠ Could not clean media/products folder: {str(e)}'))
            
            self.stdout.write(self.style.SUCCESS('✅ Existing data cleared!'))

        self.images_dir = options.get('images_dir')
        self.use_placeholders = options.get('use_placeholders')
        
        # Set default images directory to static folder if not provided
        if not self.images_dir:
            # Use static folder: static/chakki aata images/
            self.images_dir = os.path.join(settings.BASE_DIR, 'static', 'chakki aata images')
        
        # Check if images directory exists
        if os.path.exists(self.images_dir):
            self.use_placeholders = False
            self.stdout.write(self.style.SUCCESS(f'✓ Using images from: {self.images_dir}'))
        else:
            if not self.use_placeholders:
                self.stdout.write(self.style.WARNING(f'⚠ Images directory not found: {self.images_dir}'))
                self.stdout.write(self.style.WARNING('Falling back to placeholder images...'))
            self.use_placeholders = True

        self.stdout.write(self.style.SUCCESS('Starting to seed data...'))

        # Create Categories
        categories_data = [
            {
                'name': 'Wheat Atta',
                'slug': 'wheat-atta',
                'description': 'Fresh chakki ground whole wheat flour. Rich in fiber and nutrients, perfect for making rotis, chapatis, and parathas.',
            },
            {
                'name': 'Rice Flour',
                'slug': 'rice-flour',
                'description': 'Premium quality rice flour made from finest quality rice. Ideal for making dosas, idlis, and other South Indian delicacies.',
            },
            {
                'name': 'Besan (Gram Flour)',
                'slug': 'besan-gram-flour',
                'description': 'Pure chana dal flour, rich in protein. Perfect for making pakoras, besan ladoo, and Gujarati snacks.',
            },
            {
                'name': 'Multigrain Atta',
                'slug': 'multigrain-atta',
                'description': 'A healthy blend of wheat, oats, barley, and other grains. Packed with nutrients for a wholesome diet.',
            },
            {
                'name': 'Ragi Atta',
                'slug': 'ragi-atta',
                'description': 'Finger millet flour, a superfood rich in calcium and iron. Great for making ragi roti and healthy breakfast options.',
            },
            {
                'name': 'Bajra Atta',
                'slug': 'bajra-atta',
                'description': 'Pearl millet flour, traditional and nutritious. Perfect for making bajra roti, a winter favorite in North India.',
            },
        ]

        categories = {}
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={
                    'name': cat_data['name'],
                    'description': cat_data['description'],
                    'is_active': True,
                }
            )
            categories[cat_data['slug']] = category
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created category: {category.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'Category already exists: {category.name}'))

        # Create Products
        products_data = [
            {
                'name': 'Premium Whole Wheat Atta',
                'category_slug': 'wheat-atta',
                'description': 'Finest quality whole wheat flour, freshly ground in traditional chakki. Made from carefully selected premium wheat grains. Rich in fiber, protein, and essential nutrients. Perfect for soft and fluffy rotis that stay fresh longer.',
                'short_description': 'Freshly ground premium whole wheat flour for soft, healthy rotis',
                'price': Decimal('180.00'),
                'discount_price': Decimal('160.00'),
                'weight': Decimal('5.00'),
                'stock_quantity': 100,
                'is_fresh': True,
                'is_organic': False,
                'is_premium': True,
                'nutritional_info': 'Energy: 341 kcal, Protein: 12g, Fiber: 12g, Iron: 3.5mg per 100g',
                'meta_keywords': 'wheat atta, whole wheat flour, chakki atta, roti atta, fresh atta',
                'meta_description': 'Premium whole wheat chakki atta freshly ground for healthy rotis',
            },
            {
                'name': 'Organic Wheat Atta',
                'category_slug': 'wheat-atta',
                'description': '100% organic whole wheat flour, grown without pesticides or chemicals. Certified organic, freshly ground in stone chakki. Ideal for health-conscious families who want pure, natural nutrition.',
                'short_description': 'Certified organic whole wheat flour, chemical-free and natural',
                'price': Decimal('250.00'),
                'discount_price': None,
                'weight': Decimal('5.00'),
                'stock_quantity': 75,
                'is_fresh': True,
                'is_organic': True,
                'is_premium': True,
                'nutritional_info': 'Energy: 339 kcal, Protein: 13g, Fiber: 13g, Iron: 4mg per 100g. Certified Organic',
                'meta_keywords': 'organic wheat atta, organic flour, natural atta, healthy atta',
                'meta_description': 'Certified organic whole wheat atta, pure and natural',
            },
            {
                'name': 'Fine Rice Flour',
                'category_slug': 'rice-flour',
                'description': 'Super fine rice flour made from premium quality white rice. Perfectly ground for smooth texture. Ideal for making crispy dosas, soft idlis, and various South Indian breakfast items.',
                'short_description': 'Fine quality rice flour for dosas, idlis, and South Indian dishes',
                'price': Decimal('120.00'),
                'discount_price': Decimal('100.00'),
                'weight': Decimal('1.00'),
                'stock_quantity': 150,
                'is_fresh': True,
                'is_organic': False,
                'is_premium': False,
                'nutritional_info': 'Energy: 365 kcal, Protein: 6g, Carbohydrates: 80g per 100g',
                'meta_keywords': 'rice flour, idli flour, dosa flour, fine rice powder',
                'meta_description': 'Fine quality rice flour for authentic South Indian dishes',
            },
            {
                'name': 'Pure Besan (Gram Flour)',
                'category_slug': 'besan-gram-flour',
                'description': 'Premium quality besan made from golden chana dal. Freshly ground to perfection. Rich in protein and fiber. Perfect for making crispy pakoras, besan ladoo, dhokla, and Gujarati snacks.',
                'short_description': 'Premium besan for pakoras, ladoo, and traditional snacks',
                'price': Decimal('140.00'),
                'discount_price': Decimal('125.00'),
                'weight': Decimal('1.00'),
                'stock_quantity': 120,
                'is_fresh': True,
                'is_organic': False,
                'is_premium': False,
                'nutritional_info': 'Energy: 387 kcal, Protein: 22g, Fiber: 10g, Iron: 4.6mg per 100g',
                'meta_keywords': 'besan, gram flour, chana flour, pakora flour, besan ladoo',
                'meta_description': 'Premium quality besan for authentic Indian snacks and sweets',
            },
            {
                'name': 'Healthy Multigrain Atta',
                'category_slug': 'multigrain-atta',
                'description': 'Nutritious blend of wheat, oats, barley, soya, and chana. Packed with protein, fiber, and essential nutrients. Perfect for weight management and diabetes-friendly diet. Makes soft and delicious multigrain rotis.',
                'short_description': 'Nutritious blend of 5 grains for healthy multigrain rotis',
                'price': Decimal('220.00'),
                'discount_price': Decimal('200.00'),
                'weight': Decimal('5.00'),
                'stock_quantity': 80,
                'is_fresh': True,
                'is_organic': False,
                'is_premium': True,
                'nutritional_info': 'Energy: 348 kcal, Protein: 14g, Fiber: 15g, Iron: 5mg per 100g',
                'meta_keywords': 'multigrain atta, healthy flour, weight loss atta, diabetic atta',
                'meta_description': 'Healthy multigrain atta blend for nutritious rotis',
            },
            {
                'name': 'Ragi Flour (Finger Millet)',
                'category_slug': 'ragi-atta',
                'description': 'Superfood ragi flour rich in calcium and iron. Excellent for bone health and increasing hemoglobin. Perfect for making ragi roti, ragi dosa, and healthy breakfast options. Gluten-free and highly nutritious.',
                'short_description': 'Superfood ragi flour rich in calcium and iron',
                'price': Decimal('150.00'),
                'discount_price': Decimal('135.00'),
                'weight': Decimal('1.00'),
                'stock_quantity': 90,
                'is_fresh': True,
                'is_organic': False,
                'is_premium': False,
                'nutritional_info': 'Energy: 336 kcal, Protein: 7g, Calcium: 344mg, Iron: 11mg per 100g',
                'meta_keywords': 'ragi flour, finger millet, calcium rich flour, healthy flour',
                'meta_description': 'Nutritious ragi flour for healthy rotis and breakfast',
            },
            {
                'name': 'Bajra Atta (Pearl Millet)',
                'category_slug': 'bajra-atta',
                'description': 'Traditional bajra flour, a winter favorite. Rich in fiber, magnesium, and antioxidants. Perfect for making soft bajra roti with ghee. Ideal for maintaining body warmth during winters.',
                'short_description': 'Traditional bajra flour perfect for winter rotis',
                'price': Decimal('110.00'),
                'discount_price': Decimal('95.00'),
                'weight': Decimal('1.00'),
                'stock_quantity': 110,
                'is_fresh': True,
                'is_organic': False,
                'is_premium': False,
                'nutritional_info': 'Energy: 378 kcal, Protein: 11g, Fiber: 11g, Magnesium: 137mg per 100g',
                'meta_keywords': 'bajra atta, pearl millet flour, winter atta, traditional flour',
                'meta_description': 'Traditional bajra atta for delicious winter rotis',
            },
            {
                'name': 'Coarse Wheat Atta',
                'category_slug': 'wheat-atta',
                'description': 'Coarse ground wheat flour for those who prefer slightly grainy texture in rotis. Freshly ground with traditional chakki method. Perfect for making parathas and stuffed rotis with better texture.',
                'short_description': 'Coarse ground wheat flour for textured rotis and parathas',
                'price': Decimal('170.00'),
                'discount_price': None,
                'weight': Decimal('5.00'),
                'stock_quantity': 60,
                'is_fresh': True,
                'is_organic': False,
                'is_premium': False,
                'nutritional_info': 'Energy: 340 kcal, Protein: 12g, Fiber: 11g, Iron: 3.3mg per 100g',
                'meta_keywords': 'coarse atta, paratha atta, textured flour',
                'meta_description': 'Coarse ground wheat atta for textured parathas',
            },
        ]

        # Create products
        for prod_data in products_data:
            category = categories[prod_data.pop('category_slug')]
            slug = slugify(prod_data['name'])
            
            # Ensure unique slug
            base_slug = slug
            counter = 1
            while Product.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            product, created = Product.objects.get_or_create(
                slug=slug,
                defaults={
                    **prod_data,
                    'category': category,
                }
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created product: {product.name}'))
                
                # Create 4 images for each product
                if self.use_placeholders:
                    # Generate placeholder images programmatically
                    self._create_placeholder_images(product, slug)
                else:
                    # Use images from provided directory
                    self._create_images_from_directory(product, slug)
            
    def _create_images_from_directory(self, product, slug):
        """Create product images from files in the static/chakki aata images/ directory"""
        images_created = 0
        
        # Image order: front view, back view, ingredient, description
        image_order = [
            ('front view.png', 'Front View'),
            ('back view.png', 'Back View'),
            ('ingredient.png', 'Ingredient'),
            ('description.png', 'Description'),
        ]
        
        # Try to find product folder by matching product name with folder name
        product_folder = None
        
        # First, try exact name match
        product_folder_path = os.path.join(self.images_dir, product.name)
        if os.path.isdir(product_folder_path):
            product_folder = product_folder_path
        else:
            # Try to find folder that matches product name (case-insensitive)
            if os.path.isdir(self.images_dir):
                for folder_name in os.listdir(self.images_dir):
                    folder_path = os.path.join(self.images_dir, folder_name)
                    if os.path.isdir(folder_path):
                        # Compare folder name with product name (normalize)
                        if folder_name.lower().strip() == product.name.lower().strip():
                            product_folder = folder_path
                            break
        
        if not product_folder:
            self.stdout.write(self.style.WARNING(f'  ⚠ Product folder not found for "{product.name}", creating placeholders...'))
            self._create_placeholder_images(product, slug)
            return
        
        # Load images in the specified order
        for order_index, (image_filename, image_label) in enumerate(image_order):
            image_path = os.path.join(product_folder, image_filename)
            
            # Handle typo in one folder (decription vs description)
            if not os.path.exists(image_path) and image_filename == 'description.png':
                alt_path = os.path.join(product_folder, 'decription.png')
                if os.path.exists(alt_path):
                    image_path = alt_path
            
            if os.path.exists(image_path):
                try:
                    with open(image_path, 'rb') as f:
                        image_content = f.read()
                    
                    file_extension = os.path.splitext(image_path)[1].lower()
                    content_type = 'image/jpeg' if file_extension in ['.jpg', '.jpeg'] else 'image/png'
                    
                    # Create a unique filename for the uploaded image
                    safe_filename = f"{slug}_{image_label.lower().replace(' ', '_')}{file_extension}"
                    
                    image_file = SimpleUploadedFile(
                        name=safe_filename,
                        content=image_content,
                        content_type=content_type
                    )
                    
                    ProductImage.objects.create(
                        product=product,
                        image=image_file,
                        alt_text=f"{product.name} - {image_label}",
                        is_primary=(order_index == 0),  # Front view is primary
                        order=order_index
                    )
                    images_created += 1
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'  ✗ Error loading image {image_path}: {str(e)}'))
                    # Create placeholder for this missing image
                    self._create_single_placeholder_image(product, slug, order_index)
                    images_created += 1
            else:
                # If image not found, create a placeholder for this one
                self.stdout.write(self.style.WARNING(f'  ⚠ {image_label} image not found for {product.name}, creating placeholder...'))
                self._create_single_placeholder_image(product, slug, order_index)
                images_created += 1
        
        if images_created > 0:
            self.stdout.write(self.style.SUCCESS(f'  ✓ Added {images_created} images for {product.name}'))
    
    def _create_placeholder_images(self, product, slug):
        """Create placeholder images programmatically"""
        try:
            for i in range(4):
                # Create a simple colored image as placeholder using PIL
                # Colors vary slightly for each image
                color_r = min(200 + (i * 15), 255)
                color_g = min(220 - (i * 8), 255)
                color_b = min(180 + (i * 12), 255)
                
                img = Image.new('RGB', (800, 600), color=(color_r, color_g, color_b))
                
                # Add text to image to identify it
                try:
                    from PIL import ImageDraw, ImageFont
                    draw = ImageDraw.Draw(img)
                    # Use default font
                    text = f"{product.name[:30]}\nImage {i+1}"
                    # Get text bounding box
                    bbox = draw.textbbox((0, 0), text)
                    text_width = bbox[2] - bbox[0]
                    text_height = bbox[3] - bbox[1]
                    # Center the text
                    position = ((800 - text_width) // 2, (600 - text_height) // 2)
                    draw.text(position, text, fill=(255, 255, 255))
                except Exception:
                    # If text drawing fails, just use plain colored image
                    pass
                
                # Save image to BytesIO buffer
                img_buffer = BytesIO()
                img.save(img_buffer, format='JPEG', quality=85)
                img_buffer.seek(0)
                
                # Create a SimpleUploadedFile from the buffer
                image_file = SimpleUploadedFile(
                    name=f"{slug}_image_{i+1}.jpg",
                    content=img_buffer.read(),
                    content_type='image/jpeg'
                )
                
                ProductImage.objects.create(
                    product=product,
                    image=image_file,
                    alt_text=f"{product.name} - Image {i+1}",
                    is_primary=(i == 0),
                    order=i
                )
            self.stdout.write(self.style.SUCCESS(f'  ✓ Added 4 images for {product.name}'))
        except ImportError:
            # If PIL is not installed, create dummy images without PIL
            self.stdout.write(self.style.WARNING(f'  ⚠ PIL/Pillow not installed. Creating placeholder image entries...'))
            # Create a minimal 1x1 pixel image in memory
            minimal_image = b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x11\x08\x00\x01\x00\x01\x01\x01\x11\x00\x02\x11\x01\x03\x11\x01\xff\xc4\x00\x14\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x08\xff\xc4\x00\x14\x10\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xff\xda\x00\x0c\x03\x01\x00\x02\x11\x03\x11\x00\x3f\x00\xaa\xff\xd9'
            for i in range(4):
                image_file = SimpleUploadedFile(
                    name=f"{slug}_image_{i+1}.jpg",
                    content=minimal_image,
                    content_type='image/jpeg'
                )
                ProductImage.objects.create(
                    product=product,
                    image=image_file,
                    alt_text=f"{product.name} - Image {i+1}",
                    is_primary=(i == 0),
                    order=i
                )
            self.stdout.write(self.style.WARNING(f'  ⚠ Created minimal placeholder images. Install Pillow for better images: pip install Pillow'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'  ✗ Error creating images: {str(e)}'))
    
    def _create_single_placeholder_image(self, product, slug, index):
        """Create a single placeholder image when image file is not found"""
        try:
            # Create a simple colored image
            color_r = min(200 + (index * 15), 255)
            color_g = min(220 - (index * 8), 255)
            color_b = min(180 + (index * 12), 255)
            
            img = Image.new('RGB', (800, 600), color=(color_r, color_g, color_b))
            
            # Add text
            try:
                from PIL import ImageDraw
                draw = ImageDraw.Draw(img)
                text = f"{product.name[:30]}\nImage {index+1}"
                bbox = draw.textbbox((0, 0), text)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                position = ((800 - text_width) // 2, (600 - text_height) // 2)
                draw.text(position, text, fill=(255, 255, 255))
            except Exception:
                pass
            
            img_buffer = BytesIO()
            img.save(img_buffer, format='JPEG', quality=85)
            img_buffer.seek(0)
            
            image_file = SimpleUploadedFile(
                name=f"{slug}_image_{index+1}.jpg",
                content=img_buffer.read(),
                content_type='image/jpeg'
            )
            
            ProductImage.objects.create(
                product=product,
                image=image_file,
                alt_text=f"{product.name} - Image {index+1}",
                is_primary=(index == 0),
                order=index
            )
        except ImportError:
            # Fallback to minimal image if PIL not available
            minimal_image = b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x11\x08\x00\x01\x00\x01\x01\x01\x11\x00\x02\x11\x01\x03\x11\x01\xff\xc4\x00\x14\x00\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x08\xff\xc4\x00\x14\x10\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\xff\xda\x00\x0c\x03\x01\x00\x02\x11\x03\x11\x00\x3f\x00\xaa\xff\xd9'
            image_file = SimpleUploadedFile(
                name=f"{slug}_image_{index+1}.jpg",
                content=minimal_image,
                content_type='image/jpeg'
            )
            ProductImage.objects.create(
                product=product,
                image=image_file,
                alt_text=f"{product.name} - Image {index+1}",
                is_primary=(index == 0),
                order=index
            )

        self.stdout.write(self.style.SUCCESS('\n' + '='*60))
        self.stdout.write(self.style.SUCCESS('✅ Data seeding completed successfully!'))
        self.stdout.write(self.style.SUCCESS('='*60))
        self.stdout.write(self.style.SUCCESS(f'\n📊 Summary:'))
        self.stdout.write(self.style.SUCCESS(f'   • Categories: {Category.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'   • Products: {Product.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'   • Product Images: {ProductImage.objects.count()}'))
        self.stdout.write(self.style.SUCCESS('\n🚀 You can now test your APIs!'))
        self.stdout.write(self.style.SUCCESS('\n📝 API Endpoints to test:'))
        self.stdout.write(self.style.SUCCESS('   • GET /api/categories/'))
        self.stdout.write(self.style.SUCCESS('   • GET /api/products/'))
        self.stdout.write(self.style.SUCCESS('   • GET /api/products/fresh/'))
        self.stdout.write(self.style.SUCCESS('   • GET /api/products/organic/'))
        self.stdout.write(self.style.SUCCESS('   • GET /api/products/featured/'))
        self.stdout.write(self.style.SUCCESS('\n💡 Tip: Install Pillow for better placeholder images:'))
        self.stdout.write(self.style.SUCCESS('   pip install Pillow'))


