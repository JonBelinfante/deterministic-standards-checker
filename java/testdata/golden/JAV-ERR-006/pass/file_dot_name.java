// java-kind: library

package com.example;

import java.io.File;

public class FileDotName {
    public void run(String name) throws Exception {
        File.FileReader reader = new File.FileReader(name);
        try {
            reader.read();
        } finally {
            reader.close();
        }
    }
}
