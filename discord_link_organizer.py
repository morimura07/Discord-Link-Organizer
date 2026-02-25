#!/usr/bin/env python3
"""
Discord Link Organizer - GUI Application
Automatically processes Discord invite links from .txt files,
removes duplicates, and saves organized results.
"""

import re
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
from pathlib import Path
from typing import Dict, List, Set
from collections import OrderedDict


class DiscordLinkOrganizer:
    """Organizes and deduplicates Discord invite links."""
    
    # Discord invite link patterns
    DISCORD_GG_PATTERN = re.compile(r'https?://discord\.gg/([a-zA-Z0-9]+)', re.IGNORECASE)
    DISCORD_INVITE_PATTERN = re.compile(r'https?://discord\.com/invite/([a-zA-Z0-9]+)', re.IGNORECASE)
    
    def __init__(self):
        self.links_found = 0
        self.duplicates_removed = 0
        self.files_processed = 0
        
    def extract_code(self, link: str) -> tuple:
        """
        Extracts the invite code from a Discord link.
        Returns: (code_lowercase_for_comparison, original_code, full_link)
        """
        link = link.strip()
        
        # Check discord.gg format
        match = self.DISCORD_GG_PATTERN.search(link)
        if match:
            original_code = match.group(1)  # Preserve original case
            code_lower = original_code.lower()  # For case-insensitive comparison
            normalized_link = f"https://discord.gg/{original_code}"  # Preserve original case
            return code_lower, original_code, normalized_link
        
        # Check discord.com/invite format
        match = self.DISCORD_INVITE_PATTERN.search(link)
        if match:
            original_code = match.group(1)  # Preserve original case
            code_lower = original_code.lower()  # For case-insensitive comparison
            normalized_link = f"https://discord.gg/{original_code}"  # Convert to .gg format but preserve case
            return code_lower, original_code, normalized_link
        
        return None, None, None
    
    def extract_links_from_text(self, text: str) -> List[str]:
        """Extracts all Discord invite links from text."""
        links = []
        
        # Find all discord.gg links
        for match in self.DISCORD_GG_PATTERN.finditer(text):
            links.append(match.group(0))
        
        # Find all discord.com/invite links
        for match in self.DISCORD_INVITE_PATTERN.finditer(text):
            links.append(match.group(0))
        
        return links
    
    def process_file(self, file_path: Path) -> Dict[str, str]:
        """
        Processes a single .txt file and returns unique normalized links.
        Returns: dict mapping lowercase_code -> normalized_link (with original case)
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            links = self.extract_links_from_text(content)
            unique_links = OrderedDict()  # Preserves insertion order, first occurrence wins
            
            # Count all links found (including duplicates)
            for link in links:
                code_lower, original_code, normalized = self.extract_code(link)
                if code_lower:
                    self.links_found += 1
                    # Only add to unique_links if not already seen
                    if code_lower not in unique_links:
                        unique_links[code_lower] = normalized
            
            self.files_processed += 1
            return unique_links
            
        except Exception as e:
            raise Exception(f"Error processing {file_path.name}: {e}")
    
    def organize_links(self, file_paths: List[Path]) -> List[str]:
        """
        Main method to organize links from all .txt files.
        Returns sorted list of unique Discord invite links with preserved case.
        """
        all_unique_links = OrderedDict()  # lowercase_code -> normalized_link
        
        for file_path in file_paths:
            file_links = self.process_file(file_path)
            # Merge, keeping first occurrence
            for code_lower, normalized_link in file_links.items():
                if code_lower not in all_unique_links:
                    all_unique_links[code_lower] = normalized_link
        
        # Calculate duplicates
        total_before = self.links_found
        self.duplicates_removed = total_before - len(all_unique_links)
        
        # Sort links alphabetically (case-insensitive sort, but preserve original case)
        sorted_links = sorted(all_unique_links.values(), key=lambda x: x.lower())
        
        return sorted_links


class DiscordLinkOrganizerGUI:
    """GUI application for Discord Link Organizer."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Discord Link Organizer")
        self.root.geometry("800x700")
        self.root.resizable(True, True)
        
        # Variables
        self.selected_files = []
        self.processed_links = []
        self.organizer = DiscordLinkOrganizer()
        
        self.setup_ui()
        
    def setup_ui(self):
        """Sets up the user interface."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Discord Link Organizer", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # File selection section
        file_frame = ttk.LabelFrame(main_frame, text="Select Files", padding="10")
        file_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        ttk.Button(file_frame, text="Select Files", 
                  command=self.select_files).grid(row=0, column=0, padx=(0, 10))
        
        self.file_listbox = tk.Listbox(file_frame, height=4)
        self.file_listbox.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        scrollbar_files = ttk.Scrollbar(file_frame, orient="vertical", 
                                       command=self.file_listbox.yview)
        scrollbar_files.grid(row=0, column=2, sticky=(tk.N, tk.S))
        self.file_listbox.configure(yscrollcommand=scrollbar_files.set)
        
        ttk.Button(file_frame, text="Clear", 
                  command=self.clear_files).grid(row=0, column=3)
        
        # Action buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=3, pady=(0, 10))
        
        ttk.Button(button_frame, text="Process Files", 
                  command=self.process_files).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="Save Results", 
                  command=self.save_results, state=tk.DISABLED).pack(side=tk.LEFT, padx=(0, 10))
        self.save_button = button_frame.winfo_children()[1]  # Reference to save button
        
        # Results section
        results_frame = ttk.LabelFrame(main_frame, text="Results", padding="10")
        results_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        self.results_text = scrolledtext.ScrolledText(results_frame, height=15, 
                                                      wrap=tk.WORD, state=tk.DISABLED)
        self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Status bar
        self.status_label = ttk.Label(main_frame, text="Ready. Select files to begin.", 
                                     relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E))
        
        # Summary frame
        summary_frame = ttk.LabelFrame(main_frame, text="Summary", padding="10")
        summary_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E))
        
        self.summary_label = ttk.Label(summary_frame, text="No files processed yet.")
        self.summary_label.pack()
        
    def select_files(self):
        """Opens file dialog to select multiple .txt files."""
        files = filedialog.askopenfilenames(
            title="Select Text Files",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if files:
            self.selected_files = [Path(f) for f in files]
            self.file_listbox.delete(0, tk.END)
            for file_path in self.selected_files:
                self.file_listbox.insert(tk.END, file_path.name)
            self.update_status(f"Selected {len(self.selected_files)} file(s)")
            self.save_button.config(state=tk.DISABLED)
            self.processed_links = []
            self.results_text.config(state=tk.NORMAL)
            self.results_text.delete(1.0, tk.END)
            self.results_text.config(state=tk.DISABLED)
            self.summary_label.config(text="No files processed yet.")
    
    def clear_files(self):
        """Clears the selected files list."""
        self.selected_files = []
        self.file_listbox.delete(0, tk.END)
        self.update_status("Files cleared")
        self.save_button.config(state=tk.DISABLED)
        self.processed_links = []
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.config(state=tk.DISABLED)
        self.summary_label.config(text="No files processed yet.")
    
    def process_files(self):
        """Processes the selected files and displays results."""
        if not self.selected_files:
            messagebox.showwarning("No Files", "Please select at least one file to process.")
            return
        
        # Reset organizer
        self.organizer = DiscordLinkOrganizer()
        
        try:
            self.update_status("Processing files...")
            self.root.update()
            
            # Process files
            self.processed_links = self.organizer.organize_links(self.selected_files)
            
            # Display results
            self.results_text.config(state=tk.NORMAL)
            self.results_text.delete(1.0, tk.END)
            
            if self.processed_links:
                for link in self.processed_links:
                    self.results_text.insert(tk.END, link + "\n")
            else:
                self.results_text.insert(tk.END, "No Discord invite links found in the selected files.")
            
            self.results_text.config(state=tk.DISABLED)
            
            # Update summary
            summary_text = (
                f"Files processed: {self.organizer.files_processed} | "
                f"Total links found: {self.organizer.links_found} | "
                f"Duplicates removed: {self.organizer.duplicates_removed} | "
                f"Unique links: {len(self.processed_links)}"
            )
            self.summary_label.config(text=summary_text)
            
            # Enable save button
            self.save_button.config(state=tk.NORMAL)
            
            self.update_status(f"Processing complete! Found {len(self.processed_links)} unique links.")
            messagebox.showinfo("Success", 
                              f"Processing complete!\n\n"
                              f"Files processed: {self.organizer.files_processed}\n"
                              f"Total links found: {self.organizer.links_found}\n"
                              f"Duplicates removed: {self.organizer.duplicates_removed}\n"
                              f"Unique links: {len(self.processed_links)}")
            
        except Exception as e:
            error_msg = f"Error processing files: {str(e)}"
            self.update_status(error_msg)
            messagebox.showerror("Error", error_msg)
    
    def save_results(self):
        """Saves the processed links to a file."""
        if not self.processed_links:
            messagebox.showwarning("No Results", "No results to save. Please process files first.")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save Results",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    for link in self.processed_links:
                        f.write(link + '\n')
                
                self.update_status(f"Results saved to {Path(file_path).name}")
                messagebox.showinfo("Success", f"Results successfully saved to:\n{file_path}")
                
            except Exception as e:
                error_msg = f"Error saving file: {str(e)}"
                self.update_status(error_msg)
                messagebox.showerror("Error", error_msg)
    
    def update_status(self, message: str):
        """Updates the status bar."""
        self.status_label.config(text=message)
        self.root.update_idletasks()


def main():
    """Main entry point for the application."""
    root = tk.Tk()
    app = DiscordLinkOrganizerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
