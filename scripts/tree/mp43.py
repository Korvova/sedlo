import bpy, sys, os
S=sys.argv[sys.argv.index('--')+1]; O=S+'/media3/'; sc=bpy.context.scene; F=sorted(os.listdir(O+'frames')); se=sc.sequence_editor_create(); st=se.strips if hasattr(se,'strips') else se.sequences; s=st.new_image(name='f',filepath=O+'frames/'+F[0],channel=1,frame_start=1)
for f in F[1:]: s.elements.append(f)
sc.frame_start=1; sc.frame_end=len(F); sc.render.fps=24; sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1280,720,100; sc.view_settings.view_transform='Standard'; sc.render.use_sequencer=True; i=sc.render.image_settings
if hasattr(i,'media_type'): i.media_type='VIDEO'
i.file_format='FFMPEG'; g=sc.render.ffmpeg; g.format='MPEG4'; g.codec='H264'; g.constant_rate_factor='HIGH'; g.gopsize=24; g.audio_codec='NONE'; p=O+'Dressage-V6-assembly.mp4'; sc.render.filepath=p; sc.render.use_file_extension=False; bpy.ops.render.render(animation=True)
c=bpy.data.movieclips.load(p); print('#mp4',c.frame_duration,'of',len(F),'frames',tuple(c.size),round(os.path.getsize(p)/2**20,1),'MB'); assert abs(c.frame_duration-len(F))<=2 and tuple(c.size)==(1280,720)
