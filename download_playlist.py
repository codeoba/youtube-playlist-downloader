import yt_dlp
import sys
import os
import urllib.parse
import re
from deep_translator import GoogleTranslator

# Global translator instance
translator = GoogleTranslator(source='auto', target='en')

def clean_filename(title):
    # Remove illegal characters for Windows filenames
    return re.sub(r'[<>:"/\\|?*]', '', title).strip()

def translate_text(text):
    try:
        return translator.translate(text)
    except Exception:
        return text

def get_user_choice(prompt, options):
    while True:
        choice = input(prompt).strip().lower()
        if choice in options:
            return choice
        print(f"Chaguo batili. Tafadhali chagua: {', '.join(options)}")

def process_playlist_video(entry, index, download_path, ydl_opts_base, manual_rename):
    original_title = entry.get('title', f'Video {index}')
    video_id = entry.get('id')
    
    # Translate title
    print(f"\n[{index}] Original: {original_title}")
    translated_title = translate_text(original_title)
    
    final_title = translated_title
    
    if manual_rename:
        print(f"    Translated: {translated_title}")
        choice = input("    Bonyeza Enter kutumia hii, au andika jina jipya: ").strip()
        if choice:
            final_title = choice
    else:
        print(f"    -> {final_title}")

    # Clean filename
    clean_title = clean_filename(final_title)
    filename = f"{index:02d} - {clean_title}.mp4"
    if not clean_title:
        filename = f"{index:02d} - Video_{video_id}.mp4"
        
    final_path = os.path.join(download_path, filename)
    
    # Check if file already exists to skip or overwrite? 
    # yt-dlp handles this usually, but since we are looping manually, let's check.
    if os.path.exists(final_path):
        print(f"    File ipo tayari. Inaruka...")
        return

    # Prepare download options for this specific video
    # We download BY ID to ensure we get the specific video regardless of playlist changes
    video_url = f"https://www.youtube.com/watch?v={video_id}"
    
    ydl_opts = ydl_opts_base.copy()
    ydl_opts['outtmpl'] = f"{download_path}/{index:02d} - {clean_title}.%(ext)s"
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([video_url])
    except Exception as e:
        print(f"    Shida kudownload video hii: {e}")

def custom_download_logic():
    base_download_dir = os.path.join(os.path.expanduser('~'), 'Downloads', 'YouTube_Downloads')
    if not os.path.exists(base_download_dir):
        os.makedirs(base_download_dir)

    print("=======================================")
    print("   YouTube Playlist Downloader (Pro)   ")
    print("=======================================")
    print(f"Folder Mama: {base_download_dir}")
    print("=======================================")
    
    url = input("\nBandika link ya video: ").strip()
    if not url: return

    # Chagua format (Video au Audio)
    print("\nChagua Aina ya Download:")
    print("1. Video (MP4 - 480p)")
    print("2. Audio (MP3)")
    format_choice = get_user_choice("Chagua (1/2): ", ['1', '2'])

    selected_opts = {}

    if format_choice == '1':
        selected_opts = {
            'format': 'bestvideo[height<=480]+bestaudio/best[height<=480]',
            'merge_output_format': 'mp4',
            'quiet': True,
            'no_warnings': True,
            'ignoreerrors': True,
        }
    else:
        selected_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'quiet': True,
            'no_warnings': True,
            'ignoreerrors': True,
        }

    print("\nInachakata taarifa... (Subiri kidogo)")

    try:
        with yt_dlp.YoutubeDL({'extract_flat': True, 'quiet': True}) as ydl:
            info = ydl.extract_info(url, download=False)

        if 'entries' in info:
            # IT IS A PLAYLIST
            original_playlist_title = info.get('title', 'Playlist_Unknown')
            print(f"\nImegundua Playlist: {original_playlist_title}")
            
            # Translate Playlist Title
            trans_playlist_title = translate_text(original_playlist_title)
            print(f"Jina la Kingereza: {trans_playlist_title}")
            
            # Rename Playlist Option
            ren_choice = get_user_choice("\nUnataka kutumia jina hili la folder? (y=Ndio, n=Andika Jipya): ", ['y', 'n'])
            final_playlist_name = trans_playlist_title
            if ren_choice == 'n':
                final_playlist_name = input("Andika jina la folder la playlist: ").strip()
                if not final_playlist_name: final_playlist_name = trans_playlist_title

            # Create Playlist Folder
            playlist_dir = os.path.join(base_download_dir, clean_filename(final_playlist_name))
            if not os.path.exists(playlist_dir):
                os.makedirs(playlist_dir)
            print(f"Video zitaenda kwenye: {playlist_dir}")

            # Identify Start Index
            entries = list(info['entries'])
            total_videos = len(entries)
            
            # Find current video index
            parsed = urllib.parse.urlparse(url)
            params = urllib.parse.parse_qs(parsed.query)
            input_video_id = params.get('v', [None])[0]
            
            start_index = 0 # 0-based for list access
            if input_video_id:
                for i, entry in enumerate(entries):
                    if entry.get('id') == input_video_id:
                        start_index = i
                        print(f"Video uliyochagua ni namba {i + 1} kati ya {total_videos}.")
                        break
            
            # Ask Download Range
            print(f"\nChaguo la Download:")
            print(f"1. Download Playlist YOTE (Video 1 - {total_videos})")
            print(f"2. Download kuanzia HAPA (Video {start_index + 1} - {total_videos})")
            range_choice = get_user_choice("Chagua (1/2): ", ['1', '2'])
            
            actual_start_index = 0 if range_choice == '1' else start_index

            # Ask Manual Rename Option for Videos
            print(f"\nJe, unataka ku-rename kila video kabla ya kudownload? (Vinginevyo itatafsiri tu)")
            manual_rename_choice = get_user_choice("Chagua (y=Rename Manual, n=Auto-Translate): ", ['y', 'n'])
            manual_rename = (manual_rename_choice == 'y')

            print("\nInaanza kudownload moja baada ya nyingine...")
            
            # Iterate and Download
            for i in range(actual_start_index, total_videos):
                entry = entries[i]
                # Filter out private/deleted videos (usually behave weirdly in flat extract)
                if not entry: continue
                
                process_playlist_video(entry, i + 1, playlist_dir, selected_opts, manual_rename)

        else:
            # SINGLE VIDEO
            print("\nHii ni video moja (Single Video).")
            original_title = info.get('title', 'Unknown_Video')
            print(f"Title: {original_title}")
            
            # Translate
            trans_title = translate_text(original_title)
            print(f"Translated: {trans_title}")
            
            # Rename Option
            ren_choice = get_user_choice("Unataka kurename? (y/n): ", ['y', 'n'])
            final_title = trans_title
            if ren_choice == 'y':
                final_title = input("Andika jina jipya: ").strip()
            
            # Download to Root Folder
            clean_title = clean_filename(final_title)
            
            ydl_opts = selected_opts.copy()
            ydl_opts['outtmpl'] = f"{base_download_dir}/{clean_title}.%(ext)s"
            
            print(f"Inadownload kwenda: {base_download_dir}")
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])
            except Exception as e:
                print(f"Shida kudownload: {e}")

    except Exception as e:
        print(f"\nKosa kubwa: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    custom_download_logic()
    input("\nBofya Enter ili kufunga...")
