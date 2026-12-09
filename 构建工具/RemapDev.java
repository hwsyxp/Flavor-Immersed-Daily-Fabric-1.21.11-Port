import java.nio.file.*;
import java.io.*;
import java.util.*;
import java.util.zip.*;
import net.fabricmc.mappingio.*;
import net.fabricmc.mappingio.tree.*;
import net.fabricmc.mappingio.adapter.*;
import net.fabricmc.mappingio.format.*;
import net.fabricmc.mappingio.format.proguard.*;
import net.fabricmc.tinyremapper.*;

class RemapDev {
 public static void main(String[] a) throws Exception {
  if (a[0].equals("map")) {
   var tree=new MemoryMappingTree();
   MappingReader.read(Path.of(a[1]),tree);
   try(var in=Files.newBufferedReader(Path.of(a[2]))){ProGuardFileReader.read(in,"mojang","official",new MappingSourceNsSwitch(tree,"official"));}
   MappingReader.read(Path.of(a[3]),new MappingNsRenamer(tree,Map.of("named","yarn")));
   try(var writer=MappingWriter.create(Path.of(a[4]),MappingFormat.TINY_2_FILE)){tree.accept(writer);}
   return;
  }
  var builder=TinyRemapper.newRemapper().withMappings(TinyUtils.createTinyMappingProvider(Path.of(a[1]),a[2],a[3])).checkPackageAccess(true).fixPackageAccess(true).ignoreConflicts(true).threads(4);
  if (a[0].equals("mixin")) builder.extension(new net.fabricmc.tinyremapper.extension.mixin.MixinExtension());
  var tr=builder.build();
  try(var z=new ZipOutputStream(Files.newOutputStream(Path.of(a[5])))){
   for(int i=6;i<a.length;i++)tr.readClassPath(Path.of(a[i]));
   tr.readInputs(Path.of(a[4]));
   tr.apply((name,bytes)->{synchronized(z){try{z.putNextEntry(new ZipEntry(name+".class"));z.write(bytes);z.closeEntry();}catch(IOException e){throw new UncheckedIOException(e);}}});
  }finally{tr.finish();}
 }
}
