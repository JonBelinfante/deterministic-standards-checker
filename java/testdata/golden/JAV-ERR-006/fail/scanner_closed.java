// java-kind: library

package com.example;

import java.util.Scanner;

public class ScannerClosed {
    public void run(String text) {
        Scanner scanner = new Scanner(text);
        try {
            scanner.nextLine();
        } finally {
            scanner.close();
        }
    }
}
