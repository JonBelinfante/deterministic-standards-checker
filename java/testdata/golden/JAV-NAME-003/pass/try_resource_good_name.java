// java-kind: library

package com.example;

public class TryResourceGoodName {
    void run() {
        try (var goodName = open()) {
        }
    }
}
