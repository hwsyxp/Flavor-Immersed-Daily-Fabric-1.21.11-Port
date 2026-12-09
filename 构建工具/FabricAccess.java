import java.nio.file.Files;
import java.nio.file.Path;
import java.util.zip.*;
import net.fabricmc.loader.impl.lib.classtweaker.api.*;
import org.objectweb.asm.*;

/** Construct a development-only overlay using the actual loader and published Fabric API rules. */
public class FabricAccess {
    public static void main(String[] args) throws Exception {
        ClassTweaker rules = ClassTweaker.newInstance();
        for (int i = 2; i < args.length; i++) {
            ClassTweakerReader.create(rules).read(Files.readAllBytes(Path.of(args[i])), "intermediary");
        }
        int changed = 0;
        try (ZipFile game = new ZipFile(args[0]);
             ZipOutputStream out = new ZipOutputStream(Files.newOutputStream(Path.of(args[1])))) {
            for (String target : rules.getTargets()) {
                String name = target.replace('.', '/') + ".class";
                ZipEntry entry = game.getEntry(name);
                if (entry == null) throw new IllegalStateException("Rule target missing: " + name);
                ClassReader reader = new ClassReader(game.getInputStream(entry));
                ClassWriter writer = new ClassWriter(reader, 0);
                reader.accept(rules.createClassVisitor(Opcodes.ASM9, writer, null), 0);
                out.putNextEntry(new ZipEntry(name));
                out.write(writer.toByteArray());
                out.closeEntry();
                changed++;
            }
        }
        System.out.println("Fabric API rules=" + (args.length - 2) + ", target classes=" + changed);
    }
}
