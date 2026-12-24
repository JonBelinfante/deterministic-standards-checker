// java-kind: library

package com.example;

import java.util.Scanner;

public class SecondAssignment {
    public void run(String first, String second) {
        Scanner scanner = new Scanner(first);
        try {
            scanner.nextLine();
            scanner = new Scanner(second);
            scanner.nextLine();
        } finally {
            scanner.close();
        }
    }
}
