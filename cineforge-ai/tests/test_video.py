import unittest
from PIL import Image
from cineforge.video import render_video

class VideoTest(unittest.TestCase):
    def test_two_scenes(self):
        images = [Image.new("RGB", (100, 100), "navy"),
                  Image.new("RGB", (100, 100), "orange")]
        result = render_video(images, seconds=1, size=(1280, 720))
        self.assertGreater(len(result), 1000)
        self.assertEqual(result[4:8], b"ftyp")

    def test_portrait(self):
        result = render_video([Image.new("RGB", (100, 200), "red")],
                              seconds=1, size=(720, 1280), zoom=False)
        self.assertEqual(result[4:8], b"ftyp")

    def test_validation(self):
        with self.assertRaises(ValueError):
            render_video([])
        with self.assertRaises(ValueError):
            render_video([Image.new("RGB", (20, 20))], seconds=0)

if __name__ == "__main__":
    unittest.main()
