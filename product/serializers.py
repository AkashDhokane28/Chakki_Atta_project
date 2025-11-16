from rest_framework import serializers
from .models import Category, Product, ProductImage


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'image', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'alt_text', 'is_primary', 'order']
        read_only_fields = ['id']


class ProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)
    category = CategorySerializer(read_only=True)
    category_id = serializers.IntegerField(write_only=True)
    current_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    discount_percentage = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    primary_image = ProductImageSerializer(read_only=True)
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'description', 'short_description',
            'category', 'category_id', 'price', 'discount_price', 'current_price',
            'weight', 'unit', 'stock_quantity', 'is_available',
            'is_fresh', 'is_organic', 'is_premium', 'nutritional_info',
            'meta_keywords', 'meta_description', 'discount_percentage',
            'images', 'primary_image', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'slug', 'created_at', 'updated_at']


class ProductCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating products with images"""
    images = ProductImageSerializer(many=True, required=True)
    category_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Product
        fields = [
            'name', 'description', 'short_description', 'category_id',
            'price', 'discount_price', 'weight', 'unit', 'stock_quantity',
            'is_available', 'is_fresh', 'is_organic', 'is_premium',
            'nutritional_info', 'meta_keywords', 'meta_description', 'images'
        ]
    
    def validate_images(self, value):
        """Ensure minimum 4 images are provided"""
        if len(value) < 4:
            raise serializers.ValidationError("At least 4 images are required for each product")
        return value
    
    def create(self, validated_data):
        images_data = validated_data.pop('images')
        category_id = validated_data.pop('category_id')
        
        try:
            category = Category.objects.get(id=category_id)
        except Category.DoesNotExist:
            raise serializers.ValidationError({'category_id': 'Category does not exist'})
        
        # Generate slug from name
        from django.utils.text import slugify
        validated_data['slug'] = slugify(validated_data['name'])
        
        # Ensure slug is unique
        base_slug = validated_data['slug']
        counter = 1
        while Product.objects.filter(slug=validated_data['slug']).exists():
            validated_data['slug'] = f"{base_slug}-{counter}"
            counter += 1
        
        product = Product.objects.create(category=category, **validated_data)
        
        # Create product images
        for idx, image_data in enumerate(images_data):
            ProductImage.objects.create(
                product=product,
                image=image_data['image'],
                alt_text=image_data.get('alt_text', f"{product.name} - Image {idx + 1}"),
                is_primary=(idx == 0),  # First image is primary
                order=idx
            )
        
        return product
    
    def update(self, instance, validated_data):
        images_data = validated_data.pop('images', None)
        category_id = validated_data.pop('category_id', None)
        
        if category_id:
            try:
                category = Category.objects.get(id=category_id)
                instance.category = category
            except Category.DoesNotExist:
                raise serializers.ValidationError({'category_id': 'Category does not exist'})
        
        # Update other fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        instance.save()
        
        # Update images if provided
        if images_data is not None:
            # Delete existing images
            instance.images.all().delete()
            
            # Create new images
            for idx, image_data in enumerate(images_data):
                ProductImage.objects.create(
                    product=instance,
                    image=image_data['image'],
                    alt_text=image_data.get('alt_text', f"{instance.name} - Image {idx + 1}"),
                    is_primary=(idx == 0),
                    order=idx
                )
        
        return instance


class ProductListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for product listing"""
    category = CategorySerializer(read_only=True)
    primary_image = ProductImageSerializer(read_only=True)
    current_price = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    discount_percentage = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'short_description', 'category',
            'current_price', 'discount_price', 'discount_percentage',
            'weight', 'unit', 'is_available', 'is_fresh', 'is_organic',
            'is_premium', 'primary_image', 'created_at'
        ]

