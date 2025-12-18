from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase, APIClient
from .models import Player, DonationItem, PlayerDonation, PlayerPass

class PlayerTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.player_data = {
            'username': 'TestPlayer',
            'uuid': '123e4567-e89b-12d3-a456-426614174000',
            'email': 'test@example.com',
            'balance': 100.00,
            'is_active': True
        }
        self.player = Player.objects.create(**self.player_data)
    
    def test_create_player(self):
        url = reverse('player-list')
        data = {
            'username': 'NewPlayer',
            'uuid': '123e4567-e89b-12d3-a456-426614174001',
            'email': 'new@example.com',
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Player.objects.count(), 2)
    
    def test_get_players(self):
        url = reverse('player-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_update_player(self):
        url = reverse('player-detail', args=[self.player.id])
        data = {'balance': 200.00}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.player.refresh_from_db()
        self.assertEqual(self.player.balance, 200.00)
    
    def test_delete_player(self):
        url = reverse('player-detail', args=[self.player.id])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Player.objects.count(), 0)

class DonationItemTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.item_data = {
            'name': 'Diamond Sword',
            'description': 'Sharp diamond sword',
            'price': 49.99,
            'is_available': True
        }
        self.item = DonationItem.objects.create(**self.item_data)
    
    def test_create_donation_item(self):
        url = reverse('donationitem-list')
        data = {
            'name': 'Golden Apple',
            'description': 'Healing golden apple',
            'price': 9.99,
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(DonationItem.objects.count(), 2)

class PlayerDonationTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.player = Player.objects.create(
            username='TestPlayer',
            uuid='123e4567-e89b-12d3-a456-426614174000'
        )
        self.item = DonationItem.objects.create(
            name='Test Item',
            description='Test Description',
            price=19.99
        )
    
    def test_create_player_donation(self):
        url = reverse('playerdonation-list')
        data = {
            'player': self.player.id,
            'item': self.item.id,
            'is_active': True
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(PlayerDonation.objects.count(), 1)

class PlayerPassTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.player = Player.objects.create(
            username='TestPlayer',
            uuid='123e4567-e89b-12d3-a456-426614174000'
        )
    
    def test_create_player_pass(self):
        url = reverse('playerpass-list')
        data = {
            'player': self.player.id,
            'pass_name': 'VIP Pass',
            'is_active': True
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(PlayerPass.objects.count(), 1)

class IntegrationTests(TestCase):
    def test_full_workflow(self):
        # Создание игрока
        player = Player.objects.create(
            username='IntegrationPlayer',
            uuid='123e4567-e89b-12d3-a456-426614174002'
        )
        
        # Создание донатного предмета
        item = DonationItem.objects.create(
            name='Integration Item',
            description='Integration Description',
            price=29.99
        )
        
        # Покупка доната
        donation = PlayerDonation.objects.create(
            player=player,
            item=item,
            is_active=True
        )
        
        # Выдача проходки
        player_pass = PlayerPass.objects.create(
            player=player,
            pass_name='Premium Pass',
            is_active=True
        )
        
        # Проверки
        self.assertEqual(Player.objects.count(), 1)
        self.assertEqual(DonationItem.objects.count(), 1)
        self.assertEqual(PlayerDonation.objects.count(), 1)
        self.assertEqual(PlayerPass.objects.count(), 1)
        
        # Проверка связей
        self.assertEqual(player.donations.count(), 1)
        self.assertEqual(player.passes.count(), 1)
        self.assertEqual(donation.player, player)
        self.assertEqual(donation.item, item)