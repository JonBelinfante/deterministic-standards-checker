// java-kind: library

package com.example;

import java.util.Scanner;

public class LambdaBody {
    public Runnable run(String text) {
        return () -> {
            Scanner scanner = new Scanner(text);
            try {
                scanner.nextLine();
            } finally {
                scanner.close();
            }
        };
    }
}
