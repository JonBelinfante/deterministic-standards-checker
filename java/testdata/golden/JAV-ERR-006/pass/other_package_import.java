// java-kind: library

package com.example;

import com.example.io.FileReader;

public class OtherPackageImport {
    public void run(String name) {
        FileReader reader = new FileReader(name);
        try {
            reader.read();
        } finally {
            reader.close();
        }
    }
}
