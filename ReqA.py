import pygame


pygame.init()


width, height = 800, 600


class alien(pygame.sprite.Sprite):  #this is the base class for all the 3 alien types
    def __init__(self, x, y, image_path, size, points,):  #This is ran when a new alien is generated
        super().__init__()    #This calls the parent pygame.sprrite.Sprite class
        self.points = points  #stores amount of points given for when aliens destroyed
        self.image = self.load_image(image_path, size) #loads alien image


