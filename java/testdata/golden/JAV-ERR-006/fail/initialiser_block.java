// java-kind: library

package com.example;

import java.util.Scanner;

public class InitialiserBlock {
    {
        Scanner scanner = new Scanner("text");
        try {
            scanner.nextLine();
        } finally {
            scanner.close();
        }
    }
}
