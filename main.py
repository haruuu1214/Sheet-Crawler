import yt_dlp
from moviepy.video.io.VideoFileClip import VideoFileClip
import numpy as np
import cv2
from constant import Color, Video
import os

def downloadVideo(url):
    ydl_opts = {
        'format': 'best',  # 選擇最佳畫質
        'outtmpl': 'sheet_video.%(ext)s',  # 下載後的檔名格式
    }
    duration = 0
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
        info_dict = ydl.extract_info(url, download=False)
        duration = info_dict.get('duration', None)
    return duration

def loadCropImage(file_number):
    return cv2.imread(f"./crop_img/img_{file_number}.jpg")

def loadGrayImage(file_number):
    return cv2.imread(f"./gray_img/img_{file_number}.jpg")

def getImageShape(img):
    height, width = img.shape[:2]
    return height, width

# time : [start_second, end_second]
def captureFrames(start_second, end_second):
    video = VideoFileClip("sheet_video.mp4")
    for time_second in range(start_second, end_second + 1):
        video.save_frame(f"./full_img/img_{time_second}.jpg", t = time_second)

def cropImage(img, x1, x2, y1, y2, crop_img_id):
    crop_img = img[x1 : x2, y1 : y2] # 取出圖片範圍
    cv2.imwrite(f'./crop_img/img_{crop_img_id}.jpg', crop_img) # 儲存圖片
    # cv2.imshow('output', crop_img) # 彈出視窗顯示圖片
    # cv2.waitKey(0) # 按下任意鍵停止

def get_bgr(img):
    b, g, r = cv2.split(img)
    b = b.astype(np.int32)
    g = g.astype(np.int32)
    r = r.astype(np.int32)
    return b, g, r

def getSheetBounds(img):
    # :return {max_x, max_y}:
    height, width = img.shape[:2]
    b, g, r = get_bgr(img)
    xid = 0
    while xid + 2 < height and (
        b[xid][0] + b[xid + 1][0] + b[xid + 2][0] >= 200 and
        g[xid][0] + g[xid + 1][0] + g[xid + 2][0] >= 200 and
        r[xid][0] + r[xid + 1][0] + r[xid + 2][0] >= 200
    ):
        xid += 1
    return xid - 5, width

def cropImagesByTime(start_second, end_second):
    for time_second in range(start_second, end_second + 1):
        img = cv2.imread(f"./full_img/img_{time_second}.jpg") # 讀取圖檔
        max_x, max_y = getSheetBounds(img)
        cropImage(img, 0, max_x, 0, max_y, time_second)

def isNearBlack(b, g, r):
    return b + g + r < 255 * 3 - (b + g + r)

def convertGray(file_number):
    img = loadCropImage(file_number)
    height, width = getImageShape(img)
    b, g, r = get_bgr(img)
    for i in range(0, height):
        for j in range(0, width):
            if isNearBlack(b[i][j], g[i][j], r[i][j]):
                b[i][j], g[i][j], r[i][j] = Color.Black.b, Color.Black.g, Color.Black.r
            else:
                b[i][j], g[i][j], r[i][j] = Color.White.b, Color.White.g, Color.White.r
    bgr_array = cv2.merge((b, g, r))
    cv2.imwrite(f'./gray_img/img_{file_number}.jpg', bgr_array)

def convertGrayByTime(start_second, end_second):
    for i in range(start_second, end_second + 1):
        convertGray(i)

def countImageDiff(file_number1, file_number2):
    img1 = loadGrayImage(file_number1)
    img2 = loadGrayImage(file_number2)
    height1, width1 = getImageShape(img1)
    height2, width2 = getImageShape(img2)
    b1, g1, r1 = get_bgr(img1)
    b2, g2, r2 = get_bgr(img2)
    diff_cnt = 0
    for i in range(0, min(height1, height2)):
        for j in range(0, min(width1, width2)):
            if b1[i][j] != b2[i][j]:
                diff_cnt += 1
            if g1[i][j] != g2[i][j]:
                diff_cnt += 1
            if r1[i][j] != r2[i][j]:
                diff_cnt += 1
    return diff_cnt

def mergeImageSections(left_part_id, right_part_id, merge_id):
    img1 = loadCropImage(left_part_id)
    img2 = loadCropImage(right_part_id)
    height1, width1 = getImageShape(img1)
    height2, width2 = getImageShape(img2)
    b1, g1, r1 = get_bgr(img1)
    b2, g2, r2 = get_bgr(img2)
    for i in range(0, height1):
        for j in range(width1 // 2, width1):
            if 0 <= i and i < height2 and 0 <= j and j < width2:
                b1[i][j] = b2[i][j]
                g1[i][j] = g2[i][j]
                r1[i][j] = r2[i][j]
    bgr_array = cv2.merge((b1, g1, r1))
    cv2.imwrite(f'./finished_img/img_{merge_id}.jpg', bgr_array)

def isGoodColor(b, g, r):
    return abs(b - 230) <= 5 and abs(g - 241) <= 5 and abs(r - 245) <= 5

def determineSectionID(start_second, end_second):
    id1 = []
    id2 = []
    FirstFlag = True
    last_good_picture = 0
    for i in range(start_second, end_second):
        img = loadCropImage(i)
        b, g, r = get_bgr(img)
        if isGoodColor(b[2][2], g[2][2], r[2][2]):
            last_good_picture = i
            if FirstFlag:
                id1.append(i)
                FirstFlag = False
            elif countImageDiff(i, i + 1) >= 50000:
                id2.append(i)
                id1.append(i + 1)
    id2.append(last_good_picture)
    return id1, id2

def clearFolder(folder_path):
    if not os.path.exists(folder_path):
        return
    for item in os.listdir(folder_path):
        item_path = os.path.join(folder_path, item)
        try:
            if os.path.isfile(item_path) or os.path.islink(item_path):
                os.unlink(item_path)  # 刪除檔案或符號連結
            print(f"已刪除: {item_path}")
        except Exception as e:
            print(f"無法刪除 {item_path}: {e}")

def delete_mp4(file_path):
    if os.path.exists(file_path) and file_path.endswith('.mp4'):
        try:
            os.remove(file_path)
            print(f"檔案已刪除: {file_path}")
        except Exception as e:
            print(f"無法刪除檔案 {file_path}: {e}")

def delete_pdf(file_path):
    if os.path.exists(file_path) and file_path.endswith('.pdf'):
        try:
            os.remove(file_path)
            print(f"檔案已刪除: {file_path}")
        except Exception as e:
            print(f"無法刪除檔案 {file_path}: {e}")

def solve(start_second, end_second):
    captureFrames(start_second, end_second) # 捕捉畫面
    cropImagesByTime(start_second, end_second) # 裁切圖片
    convertGrayByTime(start_second, end_second) # 調整成灰階
    id1, id2 = determineSectionID(start_second, end_second) # 找出每個段落的左右圖片編號
    img_paths = []
    for i in range(len(id1)):
        mergeImageSections(id2[i], id1[i], i + 1)
        img_paths.append(f'./finished_img/img_{i + 1}.jpg')
    with open('img_path.txt', 'w') as f:
        for path in img_paths:
            f.write(path + '\n')

def main():
    delete_pdf("./sheet.pdf")
    delete_mp4("./sheet_video.mp4")
    clearFolder("./gray_img")
    clearFolder("./crop_img")
    clearFolder("./full_img")
    clearFolder("./finished_img")
    os.makedirs("gray_img", exist_ok=True)
    os.makedirs("crop_img", exist_ok=True)
    os.makedirs("full_img", exist_ok=True)
    os.makedirs("finished_img", exist_ok=True)
    video_url = Video.url
    video_duration = downloadVideo(video_url)
    solve(1, video_duration)

if __name__ == "__main__":
    main()