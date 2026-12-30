// java-kind: library

package com.example;

public class ScannerNotImported {
    public void run(String text) {
        Scanner scanner = new Scanner(text);
        try {
            scanner.nextLine();
        } finally {
            scanner.close();
        }
    }
}
