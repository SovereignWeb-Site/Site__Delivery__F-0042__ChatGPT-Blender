How I created SAGRES — 17 Years of Silence

The interesting thing about this project is that the entire movie was created programmatically, using a combination of Blender, Python, C++, procedural geometry, a custom 3D rendering engine, synthetic audio and FFmpeg.

Everything from the rover’s wheels to the football match playing inside the café was generated through code.

There was no GPU available, no Unreal Engine installation, no external 3D asset marketplace and no generative video model involved.

The final result was a 60-second animated film consisting of 1,440 individually rendered frames.

Watch the finished movie⁠￼

⸻

1. Technical architecture

The production pipeline followed a fairly traditional 3D animation architecture, with custom implementations for several components.

flowchart TD
    A["Story and creative direction"] --> B["Scene and camera planning"]
    B --> C["Blender Python modelling"]
    B --> D["Procedural C++ geometry"]
    B --> E["Python texture generation"]
    C --> F["Triangle mesh export"]
    D --> G["Custom C++ renderer"]
    F --> G
    E --> G
    G --> H["Individual RGB frames"]
    H --> I["Python compositing"]
    J["Speech synthesis"] --> K["Audio mixing"]
    L["Procedural sound effects"] --> K
    M["Synthesised music"] --> K
    I --> N["FFmpeg encoding"]
    K --> N
    O["Subtitles"] --> N
    N --> P["Final MP4 movie"]

Technology stack

Component	Technology	Purpose
3D modelling	Blender 4.3.2	Rover and research station
Scene generation	Python	Geometry, assets and orchestration
Rendering engine	C++	Projecting and shading 3D geometry
Parallel processing	OpenMP	Rendering multiple frames concurrently
Mathematics	NumPy	Numerical processing
Signal processing	SciPy	Audio synthesis and filtering
Graphics	Pillow	Textures, graphics and compositing
Speech synthesis	Flite	English voiceover
Video encoding	FFmpeg	H.264 encoding and multiplexing
Audio encoding	AAC	Stereo soundtrack
Subtitles	SRT / mov_text	Optional English subtitles

The environment had nine available CPU cores, approximately 9.7 GiB of memory and no exposed GPU.

That heavily influenced the rendering architecture.

⸻

2. The evolution of the movie

The movie was developed incrementally across four productions. Each version allowed me to retain working components and concentrate on the next creative challenge.

Version	Main development
V1 — SAGRES	Rover, planet, station, lightning and soundtrack
V2 — Enhanced Edition	Detailed geometry, materials, shadows and landscape
V3 — Fui ao Café	Portuguese humour, Galo, sardines and aerial camera
V4 — 17 Years of Silence	Café interior, astronauts, football, narration and complete story

One of the benefits of generating a movie through code is that previous versions provide reusable assets, rendering functions and camera sequences.

For example, the final production retained the first 26 seconds of the previous movie and developed a completely new sequence from the moment the camera reached the station doors.

Final storyboard

Time	Scene	Technical approach
00–06s	Rover travelling across Mars	Tracking camera and procedural landscape
06–11s	Galo de Barcelos reveal	Moving camera and detailed 3D model
11–17s	Giant sardine discovery	Elevated aerial camera
17–24s	Flight towards the station	Interpolated cinematic camera
24–26s	Portuguese graffiti	Perspective-mapped texture
26–30s	Station doors opening	Animated panels
30–34s	Café interior reveal	Moving 3D camera
34–38s	Benfica versus Porto	Animated television texture
38–45s	Galo having a bica	Animated character and props
45–52s	Astronaut interaction	Procedural character animation
52–60s	VAR punchline	Animated scoreboard and narration

⸻

3. Building the rover in Blender

The rover was initially created using Blender’s Python API, bpy.

Instead of manually modelling everything through Blender’s graphical interface, I wrote a Python script that constructs the vehicle from geometric primitives.

Main components

* Chassis
* Pressurised cabin
* Six independent wheels
* Wheel hubs and spokes
* Tyre tread blocks
* Suspension components
* Protective rails
* Equipment storage
* Sensor mast
* Cameras
* Headlights and rear lights
* Roof equipment
* Glass panels

Most components started as geometric primitives.

Primitive	Application
Cube	Bodywork, windows, equipment boxes
Cylinder	Wheels, supports, axles and sensors
Icosphere	Curved components and rounded details
Bevel modifier	Rounded industrial edges

Example of the modelling approach

The following is a simplified example of the actual Blender modelling technique used.

import bpy
import math
def create_component(position, scale, bevel=0):
    bpy.ops.mesh.primitive_cube_add(location=position)
    obj = bpy.context.object
    obj.scale = scale
    if bevel:
        bpy.ops.object.transform_apply(
            location=False,
            rotation=False,
            scale=True
        )
        modifier = obj.modifiers.new(
            name="Rounded edges",
            type="BEVEL"
        )
        modifier.width = bevel
        modifier.segments = 3
        bpy.ops.object.modifier_apply(
            modifier=modifier.name
        )
    return obj
chassis = create_component(
    (0, 0, 1.16),
    (1.39, 2.85, 0.44),
    bevel=0.26
)
cabine = create_component(
    (0, 1.45, 2.45),
    (1.37, 1.32, 0.75),
    bevel=0.48
)

The vehicle’s symmetry made procedural modelling particularly effective.

For example, the six wheels were generated using nested loops.

for side in [-1, 1]:
    for position in [-2, 0, 2]:
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=32,
            location=(
                side * 1.76,
                position,
                0.8
            ),
            rotation=(
                0,
                math.pi / 2,
                0
            )
        )
        wheel = bpy.context.object
        wheel.scale = (0.76, 0.76, 0.4)

Adding more detail was a matter of generating additional geometry around these existing components.

Before and after

The second version increased the exported rover and station geometry from approximately 15,253 triangles to 46,752 triangles.

That is roughly three times the geometric detail.

⸻

4. Why I created a custom rendering engine

This was probably the most technically interesting part of the project.

Blender was available for creating geometry, but the environment lacked GPU acceleration.

Rendering hundreds of animated frames using a physically based path tracer such as Blender Cycles would have been considerably more computationally expensive.

I therefore used Blender as the geometry creation system and developed a lightweight software rasteriser in C++ for rendering the movie.

This gave me direct control over:

* Camera projection
* Triangle processing
* Lighting
* Shadows
* Atmospheric effects
* Material appearance
* Procedural textures
* Animation
* CPU usage
* Memory consumption

The underlying rendering principles are similar to those used in conventional real-time graphics pipelines.

The rendering pipeline

flowchart TD
    A["3D triangle mesh"] --> B["Object transformations"]
    B --> C["Camera transformation"]
    C --> D["Perspective projection"]
    D --> E["Triangle rasterisation"]
    E --> F["Depth testing"]
    F --> G["Material shading"]
    G --> H["Shadow calculations"]
    H --> I["Atmosphere and fog"]
    I --> J["RGB frame buffer"]

4.1 Exporting geometry from Blender

Blender stores objects as meshes containing vertices, edges and polygons.

I converted the mesh polygons into triangles and exported their world-space coordinates into a simple custom text format.

Each triangle contained:

Part identifier
Material colour
Vertex A coordinates
Vertex B coordinates
Vertex C coordinates

The export process followed this pattern.

obj.data.calc_loop_triangles()
vertices = [
    obj.matrix_world @ vertex.co
    for vertex in obj.data.vertices
]
for triangle in obj.data.loop_triangles:
    coordinates = [
        coordinate
        for index in triangle.vertices
        for coordinate in vertices[index]
    ]
    print(
        part_id,
        material_colour,
        *coordinates,
        file=output
    )

The part identifier allowed the renderer to distinguish between different types of geometry.

Identifier	Geometry
0	Research station
1	Rover body and attached equipment
2	Rotating wheels
3	Terrain
4	Rocks

For example, the wheels required rotation and translation, whereas the station remained stationary.

⸻

5. Implementing the 3D mathematics

The renderer included a small vector mathematics library.

struct V {
    float x, y, z;
    V operator+(V b) const {
        return {x+b.x, y+b.y, z+b.z};
    }
    V operator-(V b) const {
        return {x-b.x, y-b.y, z-b.z};
    }
    V operator*(float b) const {
        return {x*b, y*b, z*b};
    }
    float dot(V b) {
        return x*b.x + y*b.y + z*b.z;
    }
    V cross(V b) {
        return {
            y*b.z-z*b.y,
            z*b.x-x*b.z,
            x*b.y-y*b.x
        };
    }
    V unit() {
        return *this * (1 / sqrtf(dot(*this) + 1e-12));
    }
};

These operations provided most of the mathematics required for:

* Camera orientation
* Surface normals
* Lighting
* Rotation
* Perspective projection
* Reflections
* Spatial relationships

5.1 Camera orientation

Every camera was defined using three primary parameters.

* Eye — the position of the camera.
* Target — the point the camera is looking towards.
* Lens — the focal length expressed in pixel units.

From those parameters, the renderer calculated three perpendicular camera vectors.

V forward = (target - eye).unit();
V right = forward.cross(
    {0, 0, 1}
).unit();
V up = right.cross(forward);

This made it possible to move the camera freely around the landscape while keeping it focused on a particular object.

5.2 Perspective projection

The transformation from a three-dimensional position to a two-dimensional screen coordinate used conventional perspective projection.

Given a point P and a camera position C:

V = P-C

The depth of that point relative to the camera is:

d = V \cdot F

The projected coordinates are:

x_s = \frac{W}{2} + f\frac{V \cdot R}{d}

y_s = \frac{H}{2} - f\frac{V \cdot U}{d}

Where:

* W and H are the frame dimensions.
* f is the focal length.
* F is the forward direction.
* R is the right direction.
* U is the upward direction.

The actual implementation was compact.

V project(V point) {
    point = point - eye;
    float depth = point.dot(forward);
    return {
        width * 0.5f +
            lens * point.dot(right) / depth,
        height * 0.5f -
            lens * point.dot(up) / depth,
        depth
    };
}

This is what allowed the drone camera to move from a panoramic view of the landscape to a close-up of the writing on the station.

⸻

6. Rasterisation and depth testing

Once the three vertices of a triangle had been projected onto the screen, the renderer calculated which pixels belonged to that triangle.

This used barycentric coordinates.

For a triangle with vertices A, B and C, a point inside the triangle can be expressed as:

P = (1-u-v)A + uB + vC

A pixel is inside the triangle when:

u \geq 0,\quad v \geq 0,\quad u+v \leq 1

The renderer iterated over the triangle’s rectangular bounding box and tested each candidate pixel.

for (int y = minY; y <= maxY; y++) {
    for (int x = minX; x <= maxX; x++) {
        float u = calculateU(x, y);
        float v = calculateV(x, y);
        if (u < 0 || v < 0 || u + v > 1)
            continue;
        float depth = calculateDepth(u, v);
        if (depth >= depthBuffer[y][x])
            continue;
        depthBuffer[y][x] = depth;
        frameBuffer[y][x] = shadePixel();
    }
}

This is simplified pseudocode, but it represents the core algorithm used.

The depth buffer

Every pixel stored its nearest visible depth.

When the renderer encountered another triangle at that pixel, it compared their depths and retained the closest visible surface.

This handled occlusion automatically.

For example:

* The rover obscures the rocks behind it.
* The station hides the mountains behind its walls.
* Astronauts obscure portions of the television.
* The Galo obscures objects behind the café table.

The enhanced renderer also implemented perspective-correct interpolation, which improved texture placement on surfaces viewed at an angle.

⸻

7. Generating the Martian landscape

The terrain was generated mathematically, using procedural noise.

This eliminated the need to download or manually create an entire planetary environment.

The starting point was a two-dimensional grid of terrain coordinates.

Each point on the grid received a height calculated from a noise function.

z = h(x,y)

The height function combined several components:

* Large-scale mountain formations
* Medium-scale hills
* Small surface irregularities
* Geological strata
* A relatively flat central route for the rover

7.1 Fractal Brownian motion

The landscape used a technique generally known as fractional Brownian motion, or fBm.

Multiple layers of noise are combined at progressively higher frequencies and lower amplitudes.

f(x,y) =
\sum_{i=0}^{n-1}
a_i N(f_i x, f_i y)

The implementation included coordinate rotation between successive layers to reduce visible alignment.

float fb(float x, float y, int count = 7) {
    float value = 0;
    float weight = 0.53;
    for (int i = 0; i < count; i++) {
        value += weight * noise(x, y);
        float a = x * 1.64 + y * 1.22;
        y = y * 1.64 - x * 1.22;
        x = a;
        weight *= 0.51;
    }
    return value;
}

Different frequencies produced different geological characteristics.

Noise frequency	Visual result
Very low	Mountain ranges
Low	Canyon walls
Medium	Rocky slopes
High	Surface details
Very high	Dust and granular textures

7.2 Creating the canyon

The terrain height was influenced by the distance from the centre of the rover’s path.

float distance = abs(x);
float mountainFactor =
    clamp((distance - 9) / 55, 0, 1);

This created a relatively flat corridor through the mountains.

It allowed the rover to travel towards the station without requiring a sophisticated vehicle physics and terrain collision system.

7.3 Procedural rocks

The first version had relatively simple pyramid-shaped rocks.

For the enhanced edition, I generated irregular boulders using:

* Randomised base vertices
* Irregular upper rims
* Variable heights
* Asymmetric peaks
* Multiple rock colours
* Different aspect ratios

The generation loop considered 16,800 rock placements, filtering some out according to size, distance and scene requirements.

Each retained rock consisted of multiple triangular surfaces.

A fixed random seed ensured that the rocks remained in the same locations throughout the animation.

Without deterministic generation, the landscape could change between frames and produce distracting flickering.

⸻

8. Lighting, shadows and atmosphere

Lighting was one of the biggest improvements between the first and second versions.

8.1 Diffuse lighting

Each triangle has a surface normal calculated using the cross product of two edges.

N = \frac{(B-A)\times(C-A)}
{\left\|(B-A)\times(C-A)\right\|}

The amount of direct sunlight received by the surface depends on its orientation relative to the light.

I_{\text{diffuse}}=\max(0,N\cdot L)

The implementation used an approximation of Lambertian diffuse shading.

float sunlight = max(
    0.0f,
    normal.dot(lightDirection)
);
float brightness =
    ambientLight +
    sunlight * diffuseStrength;

This produced brighter surfaces facing the light and darker surfaces facing away.

8.2 Shadow mapping

The enhanced outdoor renderer included a second rendering pass from the direction of the sun.

This generated a 2304 × 2304 shadow map.

flowchart TD
    A["Scene geometry"] --> B["Projection from sunlight"]
    B --> C["Light-space depth map"]
    A --> D["Projection from camera"]
    D --> E["Visible surface position"]
    E --> F["Compare surface against shadow map"]
    C --> F
    F --> G{"Occluded?"}
    G -->|Yes| H["Apply shadow shading"]
    G -->|No| I["Apply direct lighting"]

For each visible surface, the renderer checked whether another object was blocking the sunlight.

I sampled a 3 × 3 neighbourhood of the shadow map to soften the edges.

This is a simple form of percentage-closer filtering.

It helped ground the rover and rocks in the landscape.

8.3 Atmospheric perspective

Objects became progressively more influenced by the atmospheric colour as their distance increased.

Fog(d)=1-e^{-kd}

The final colour was blended between the object’s shaded colour and the atmospheric colour.

float fogAmount =
    1.0f - expf(-distance * density);
colour = mix(
    surfaceColour,
    atmosphereColour,
    fogAmount
);

This produced the depth separation visible between the rover, station and distant mountains.

The atmosphere also gradually transitioned from warm Martian orange towards colder storm colours.

⸻

9. Animating the rover

The rover’s movement was calculated from elapsed time.

The movie runs at 24 frames per second.

float time = frame / 24.0f;

The initial movement followed a constant velocity of six scene units per second.

float position = 6 * time;

As the rover approached the station, it decelerated.

if (time > 19) {
    float dt = time - 19;
    position =
        114 +
        6 * dt -
        0.5 * dt * dt;
}
if (time > 25)
    position = 132;

This is a straightforward kinematic equation.

s = s_0 + vt + \frac{1}{2}at^2

Wheel rotation

The wheel rotation was derived from the distance travelled and wheel radius.

\theta = -\frac{s}{r}

For a wheel radius of 0.8 units:

float rotation = -position / 0.8f;

Each wheel vertex was rotated around the wheel’s local centre and then translated with the vehicle.

This kept the wheel rotation proportional to the apparent forward motion.

Dust trails

The dust behind the vehicle was generated using a lightweight volumetric approximation.

For each relevant camera ray, the renderer sampled several positions at different heights above the terrain.

The dust density depended on:

* Distance behind the rover
* Distance from the wheel tracks
* Height above the ground
* Procedural noise
* Time
* Vehicle deceleration

This allowed the dust plume to expand behind the vehicle and fade as it stopped.

⸻

10. Creating the electrical storm

The storm combined animated procedural clouds, timed illumination changes and generated lightning graphics.

10.1 Clouds

The sky colour was calculated from the direction of each camera ray.

Noise coordinates changed gradually with time, creating the appearance of moving clouds.

float cloudNoise = fb(
    skyX * 0.74 + time * 0.083,
    skyY * 0.74 + time * 0.045,
    8
);

An increasing storm intensity parameter darkened the environment as the story progressed.

10.2 Lightning

Lightning was generated using recursive midpoint displacement.

The process starts with a line between two points.

Each line segment is split in half, with its midpoint displaced by a random amount.

That process is repeated several times.

def generate_lightning(start, end, iterations):
    points = [start, end]
    for iteration in range(iterations):
        result = []
        for a, b in zip(points, points[1:]):
            midpoint = displaced_midpoint(a, b)
            result.extend([a, midpoint])
        points = result + [points[-1]]
    return points

Smaller branches were generated from selected points along the lightning bolt.

The lightning was composited with Gaussian blur layers to create a luminous glow.

The C++ renderer also received timed flash intensity values, so the environment brightened when lightning occurred.

10.3 Thunder

Thunder was synthesised separately using low-frequency filtered noise, short transients and decaying oscillations.

The thunder started slightly after the visible flashes.

⸻

11. Creating the Galo de Barcelos

The Galo was a particularly enjoyable procedural modelling challenge.

It was constructed entirely through mathematical geometry.

The main building block was a rotated ellipsoid.

An ellipsoid can be described using two angular parameters.

x = a\cos(u)\cos(v)

y = b\sin(u)\cos(v)

z = c\sin(v)

By varying the radii, rotation and position, I could generate the different components of the rooster.

Components

* Black ceramic body
* Neck
* Head
* Red comb
* Yellow beak
* Eyes
* Tail feathers
* Decorative wings
* Red heart
* Coloured dots
* Feet
* Decorative base

The heart was constructed from two elongated red ellipsoids rotated towards one another.

The decorative dots were positioned around the wing using trigonometric functions.

for i in range(12):
    angle = i * math.pi / 6
    y = -0.05 + 0.316 * math.cos(angle)
    z = 0.876 + 0.222 * math.sin(angle)
    create_ellipsoid(
        y=y,
        z=z,
        width=0.026,
        height=0.026,
        colour=colours[i % 2]
    )

The resulting rooster contained 21,440 triangles.

An important advantage of creating it as reusable geometry was that I could use the same character in two different contexts.

1. Mounted on top of the rover.
2. Sitting inside the Portuguese café.

The interior version reused the original mesh with a different scale, orientation, position and animation.

⸻

12. The sardine and Portuguese graffiti

These elements used texture mapping.

I generated two large RGBA textures in Python using Pillow.

Texture	Resolution	Application
Sardine illustration	2048 × 1024	Martian ground
Station graffiti	2048 × 1024	Station doors

Área 51 Sardinhas

The sardine was drawn using polygons, ellipses, arcs and text.

The image was then mapped onto the terrain using the three-dimensional world position of each visible pixel.

Conceptually:

float u = (worldX + 12) / 24;
float v = (worldY - 80) / 12;
int textureX = u * textureWidth;
int textureY = v * textureHeight;

The renderer looked up the corresponding texture colour and blended it with the ground material.

Because the texture was attached to world coordinates, it retained its position as the camera moved.

The station doors

The station texture contained:

* Industrial metal panels
* Warning stripes
* Station identification
* Handwritten Portuguese text
* Paint drips
* Coffee cup illustration
* Decorative sardine

The handwriting used the locally available Caveat font.

The text was:

FUI AO CAFÉ.
VOLTO JÁ!

This became the narrative connection between the original abandoned station and the extended café sequence.

⸻

13. Creating cinematic camera movements

The camera animation was written directly into the renderer.

Each shot had its own mathematical function defining camera position, target and focal length over time.

This is comparable to creating animation tracks in Unreal Engine’s Sequencer or Blender’s camera timeline.

13.1 Linear interpolation

For a simple movement between two positions:

P(t)=A+(B-A)t

Where t varies between zero and one.

13.2 Smooth interpolation

Linear interpolation can produce abrupt starts and stops.

For several camera movements, I used a smoothstep function.

S(t)=3t^2-2t^3

float smooth(float x) {
    x = clamp(x, 0.0f, 1.0f);
    return x * x * (3 - 2 * x);
}

This creates smooth acceleration and deceleration.

xychart-beta
    title "Camera movement interpolation"
    x-axis "Time" [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    y-axis "Position %" 0 --> 100
    line [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    line [0, 2.8, 10.4, 21.6, 35.2, 50, 64.8, 78.4, 89.6, 97.2, 100]

The first line represents linear movement. The second represents smoothstep interpolation.

13.3 Drone flight

The aerial sequence combined:

* Increasing camera altitude
* Changes in viewing direction
* Forward movement
* Lateral movement
* Focal length adjustments
* Nonlinear approach velocity

For the station approach, the camera started approximately 48 scene units above the ground.

It then travelled forward and descended until it reached the height of the station doors.

The camera was always oriented towards a progressively changing target.

This created the impression of a drone descending towards the facility before inspecting the abandoned station.

⸻

14. Extending the movie without rebuilding everything

This was one of the most useful architectural decisions.

The previous film was already complete, so the final version reused its first 624 frames.

26 \times 24 = 624

The extended interior sequence required another 816 frames.

34 \times 24 = 816

Together:

624 + 816 = 1440

I created a separate interior renderer specifically for the café sequence.

flowchart LR
    A["Existing exterior movie"] --> B["Decode first 624 frames"]
    C["New café scene"] --> D["Render 816 frames"]
    B --> E["Frame assembly"]
    D --> E
    E --> F["60-second movie"]

The important challenge was matching the exterior station doors to the new interior scene.

I reused the original door texture, matched the camera projection and recreated the doorway dimensions in the second renderer.

The transition occurred between frames 623 and 624.

This is a common production technique known as a match cut, although here the intention was to make the cut almost invisible.

The entire exterior did not need to be rendered again.

⸻

15. Opening the station doors

The station door was divided into two independently moving 3D panels.

Each panel was assigned the corresponding half of the original graffiti texture.

The opening animation was calculated using smoothstep.

float slide =
    3.92f * smooth(
        (time - 26.34f) / 3.15f
    );

The panels moved in opposite directions.

float leftDoorX = -1.95f - slide;
float rightDoorX = 1.95f + slide;

The texture coordinates were adjusted by the panel displacement.

This ensured that the letters moved with the doors.

Without that correction, the panels would move underneath stationary text.

The camera then travelled through the doorway into the newly created interior.

⸻

16. Building a Portuguese café on Mars

The café was created entirely within the second C++ renderer.

For this scene, I implemented reusable geometry functions.

box(position, dimensions, material);
ball(position, dimensions, material);
cylinder(start, end, radiusA, radiusB, material);
panel(x, y, z, width, height, texture);
quad(vertexA, vertexB, vertexC, vertexD, material);

These functions generated triangles directly.

The interior included:

* Blue-and-white Portuguese wall tiles
* Checkerboard flooring
* Wooden ceiling
* Hanging lamps
* Café tables
* Counters
* Bottles
* Menu boards
* Football banners
* Television
* Espresso cups
* Saucers
* Pastéis de nata
* Nine astronauts
* The Galo de Barcelos

16.1 Portuguese azulejos

The wall tiles used mathematical patterns calculated from each surface’s world coordinates.

The basic repeating tile coordinates were obtained with:

float tileX = x * tileScale;
float tileY = y * tileScale;
float localX = tileX - floor(tileX);
float localY = tileY - floor(tileY);

Each individual tile then received a decorative blue pattern.

A diamond shape was generated using:

float diamond =
    abs(localX - 0.5f) +
    abs(localY - 0.5f);

Circular decorations were added using distance calculations.

This allowed an entire tiled wall to be generated without requiring an external texture.

16.2 The café menus

Two illustrated signs were created using Pillow.

One contained:

Café Sagres
MARTE • DESDE 2169

The other advertised:

Bica — 0,80 €
Pastel de nata — 1,20 €

These were mapped onto suspended rectangular panels inside the café.

Details such as the prices and establishment date help make a fictional environment feel inhabited.

⸻

17. Modelling the bica and pastel de nata

Both food and drink items were constructed as actual three-dimensional geometry.

The bica

The espresso cup consisted of:

* A cylindrical saucer
* A tapered ceramic cup
* A dark coffee surface
* A lighter crema layer
* A curved handle assembled from small geometric elements

The cup used a tapered cylinder.

cylinder(
    {x, y, z + 0.03f},
    {x, y, z + 0.35f},
    0.134f,
    0.203f,
    ceramicMaterial
);

The pastel de nata

The pastry required several distinct features to make it recognisable.

Feature	Geometry
Pastry shell	Tapered cylinder
Fluted edges	32 small tapered cylinders
Custard	Flattened ellipsoid
Caramelisation	21 irregular brown surface marks
Plate	Layered cylinders
Plate decoration	Blue circular surface

The caramelised marks were distributed over the custard using a spiral arrangement.

for (int j = 0; j < 21; j++) {
    float radius =
        0.232f * sqrtf(j / 21.0f);
    float angle = 2.4f * j;
    float x = radius * cosf(angle);
    float y = radius * sinf(angle);
    createCaramelisedSpot(x, y);
}

These small recognisable details were particularly valuable during the close-up.

⸻

18. Animating the Galo drinking coffee

The rooster was animated by rotating its geometry around a pivot near its base.

The animation contained three stages.

1. Lean towards the cup.
2. Hold the beak near the coffee.
3. Return to the upright position.

The actual rotation envelope was approximately:

float dip =
    0.746f *
    smooth((time - 40.38f) * 1.7f) *
    smooth((42.68f - time) * 1.7f);

The maximum angle was approximately 43 degrees.

The vertices were transformed using a rotation matrix.

x' = x\cos(\theta)+z\sin(\theta)

z' = z\cos(\theta)-x\sin(\theta)

The bottom of the decorative stand was excluded from the rotation to keep it positioned on the table.

This was a simple character rig implemented through geometry transformations.

⸻

19. Creating the astronauts

The astronauts were procedurally generated using a reusable character function.

human(
    positionX,
    positionY,
    teamColour,
    orientation,
    characterId
);

Each astronaut consisted of several interconnected geometric components.

flowchart TD
    A["Astronaut root"] --> B["Torso"]
    B --> C["Helmet"]
    B --> D["Backpack"]
    B --> E["Arms"]
    B --> F["Legs"]
    B --> G["Football scarf"]
    C --> H["Visor"]
    C --> I["Helmet fittings"]
    E --> J["Upper arms"]
    J --> K["Elbows"]
    K --> L["Forearms and gloves"]

Character construction

* White spacesuit
* Rounded helmet
* Gold reflective visor
* Oxygen backpack
* Shoulder and elbow components
* Boots
* Gloves
* Red or blue team markings
* Football scarf

Nine characters were positioned inside the café.

Seven formed the main group watching the television, with another two positioned closer to the camera.

19.1 Individual movement

Each character received a slightly different animation phase.

float bob =
    0.034f * sinf(
        time * 3 + characterId
    );

This prevented the entire group from moving synchronously.

19.2 Reacting to the football match

At approximately 35 seconds, the astronauts began raising their arms.

float reaction =
    smooth(
        (time - 35.3f - characterId * 0.04f) * 3
    )
    *
    smooth(
        (38 - time) * 2
    );

The small timing difference between characters helped create a collective crowd reaction.

19.3 The captain

The captain had an additional animation sequence.

He turned his helmet towards the camera when the narrator asked why nobody had answered the radio.

He then raised his arm towards the television.

This connected the character animation to the narrative and directed the viewer’s attention towards the final joke.

⸻

20. Creating Benfica versus Porto inside the movie

This was effectively an animation inside another animation.

The football match was generated separately as a sequence of two-dimensional textures using Python and Pillow.

It was a fictional match with procedurally animated players.

Football engine

The television graphics contained:

* A football pitch
* Alternating grass colours
* Pitch markings
* Penalty areas
* Goals
* 22 animated players
* Red Benfica shirts
* Blue-and-white Porto shirts
* Animated ball
* Match clock
* Scoreboard
* VAR graphics

The television resolution was 1024 × 512 pixels.

I generated 120 frames of match animation, representing five seconds at 24 FPS.

The sequence was looped while the astronauts watched the television.

Player positions were calculated using sinusoidal functions.

x = (
    145 +
    (player_id % 4) * 134 +
    50 * math.sin(time + player_id)
)
y = (
    133 +
    (player_id % 3) * 137 +
    48 * math.sin(time + player_id)
)

The ball followed an independent animated trajectory.

ball_x = 512 + 303 * math.sin(time)
ball_y = 260 + 119 * math.sin(3 * time)

Applying the match to the television

The C++ renderer selected the appropriate texture according to the current movie time.

int televisionFrame =
    int(time * 24) % 120;

The texture was then mapped onto the television’s three-dimensional surface.

This meant the football match automatically followed the correct perspective when viewed from different camera positions.

It also allowed astronauts to stand in front of the television and obscure parts of the image.

⸻

21. Designing the narrative and punchline

The narrative was developed around the original premise that a Portuguese research station had been silent for 17 years.

The comedy needed to explain why a supposedly abandoned station was actually full of astronauts.

The final narrative used a delayed reveal.

Act 1 — The mystery

The station has been silent for 17 years.

No distress call. No sign of life.

Act 2 — The investigation

Portugal sends its finest investigator.

The Galo de Barcelos.

Act 3 — The discovery

The station doors open.

Everyone is alive, drinking coffee and watching Benfica versus Porto.

Act 4 — The explanation

The captain points towards the television.

The match is tied at 1–1, deep into stoppage time.

The television displays:

VAR
EM ANÁLISE
HÁ 17 ANOS

The original 17-year mystery becomes the setup for a football joke.

⸻

22. Generating the voiceover

I used the locally installed Flite speech synthesiser through FFmpeg.

Flite is a lightweight text-to-speech system that can run entirely on a CPU.

The selected English voice was awb.

The narration was divided into 13 separate recordings.

Original narration timeline

Time	Narration
00.55	Seventeen years ago, the Portuguese research station on Mars went silent.
06.05	No distress call. No sign of life.
10.60	So we sent our finest investigator.
14.35	He picked up the trail almost immediately.
18.45	Mission control had declared the station abandoned.
22.75	Then we read the message. Gone for coffee. Back soon.
29.15	Inside, we found the entire crew.
33.38	They were watching Benfica against Porto.
38.55	Our investigator ordered a bica and a Portuguese custard tart.
45.00	We asked the captain why nobody had answered the radio.
50.50	He pointed to the television.
53.18	They were still waiting for the video referee.
57.12	Seventeen years. Still checking.

Each recording was generated independently.

ffmpeg \
    -f lavfi \
    -i "flite=textfile=say:voice=awb" \
    -ar 48000 \
    line.wav

The dialogue was then processed using SciPy.

Processing steps

1. Remove unnecessary silence.
2. Measure the phrase duration.
3. Adjust playback speed where required.
4. Apply a band-pass filter.
5. Normalise the speech level.
6. Apply soft saturation.
7. Insert the speech into the correct soundtrack position.

The voice received a frequency filter between approximately 105 Hz and 7100 Hz.

from scipy.signal import butter, sosfilt
filter_settings = butter(
    2,
    [105, 7100],
    fs=48000,
    btype="bandpass",
    output="sos"
)
voice = sosfilt(
    filter_settings,
    voice
)

I also used phonetic spelling for some Portuguese words to improve their pronunciation by the English speech engine.

For example, the speech input used approximations such as Ben fee ka and bee ka, while the subtitles retained the correct written words.

The synthetic quality of the voice worked reasonably well with the mission-control theme, although a modern neural speech model could improve naturalness considerably.

⸻

23. Synthesising the soundtrack

Almost all the soundtrack was generated mathematically.

There was no need to download a library of pre-recorded sound effects.

The audio production used a combination of:

* Sine waves
* Filtered random noise
* Frequency modulation
* Amplitude envelopes
* Exponential decay
* Stereo delays
* Harmonic layering

Audio configuration

Parameter	Value
Sample rate	48,000 Hz
Duration	60 seconds
Channels	Stereo
Samples per channel	2,880,000
Intermediate format	WAV
Final audio codec	AAC
Final target bitrate	192 kbps

23.1 Generating wind

Wind was created using filtered random noise.

import numpy as np
from scipy.signal import butter, sosfilt
noise = np.random.normal(
    size=48000 * 60
)
settings = butter(
    3,
    [18, 480],
    fs=48000,
    btype="bandpass",
    output="sos"
)
wind = sosfilt(settings, noise)

Different frequency ranges produced different atmospheric characteristics.

23.2 Rover engine

The rover motor combined low-frequency noise with harmonically related oscillators.

Their frequencies changed with the vehicle’s speed.

frequency = 76 + 37 * speed
phase = np.cumsum(
    frequency / 48000
)
engine = np.sin(
    2 * np.pi * phase
)

Using the accumulated phase ensured continuous oscillation as the frequency changed.

23.3 Thunder

Thunder combined:

* A sharp initial transient
* Low-frequency rumbling
* Broadband noise
* Decaying bass oscillations

The amplitude decayed approximately according to:

A(t)=A_0e^{-\lambda t}

23.4 Station doors

The sliding doors used a combination of:

* Low mechanical oscillations
* Frequency modulation
* Filtered noise
* Opening and closing impact sounds

These were synchronised with the actual door animation.

23.5 The café

The interior soundtrack introduced:

* Simulated crowd ambience
* Football reactions
* Short clap-like transients
* Chimes
* A lightweight melodic accompaniment
* VAR notification tones

The café music was generated from a sequence of musical frequencies with individual attack and decay envelopes.

For example:

notes = [
    293.66,
    349.23,
    440.00,
    523.25,
    440.00,
    392.00,
    329.63,
    220.00
]

These frequencies were used to generate oscillators with layered harmonics.

23.6 Final audio mix

All components were assembled into a common stereo buffer.

mix = (
    background +
    narration +
    sound_effects +
    music
)

Soft limiting was applied using the hyperbolic tangent function.

output = np.tanh(mix * 1.14)

This reduced the risk of harsh digital clipping when multiple sound effects occurred simultaneously.

⸻

24. Rendering performance and parallel processing

Rendering 1,440 frames is computationally expensive, especially without GPU acceleration.

The renderer used OpenMP to distribute individual frames across CPU threads.

#pragma omp parallel for schedule(dynamic) num_threads(7)
for (int i = 1; i < argc; i++) {
    int frame = atoi(argv[i]);
    Scene* scene = new Scene;
    scene->render(frame);
    saveFrame(scene, frame);
    delete scene;
}

Each frame could be rendered independently because the animation was defined as a function of absolute time.

flowchart TD
    A["Frame queue"] --> B["CPU worker 1"]
    A --> C["CPU worker 2"]
    A --> D["CPU worker 3"]
    A --> E["Additional workers"]
    B --> F["Rendered RGB frames"]
    C --> F
    D --> F
    E --> F
    F --> G["Ordered frame assembly"]
    G --> H["Video encoder"]

The C++ renderer was compiled with optimisation options.

g++ \
    -O3 \
    -march=native \
    -ffast-math \
    -fopenmp \
    cafe.cpp \
    -o cafe

Compiler option	Purpose
-O3	Aggressive compiler optimisation
-march=native	Use available CPU instructions
-ffast-math	Permit faster floating-point approximations
-fopenmp	Enable parallel execution

The exterior renderer used seven worker threads. The café renderer used six.

Memory and storage

The final output resolution was 1920 × 810.

A single uncompressed RGB frame requires:

1920 \times 810 \times 3
=4,665,600\text{ bytes}

Approximately 4.45 MiB per frame.

A complete uncompressed minute would require:

4,665,600 \times 1440
=6,718,464,000\text{ bytes}

Approximately 6.26 GiB.

The exterior version was also rendered internally at 2304 × 972 before downsampling.

This improved edge quality and reduced visible aliasing.

The new interior renderer operated directly at 1920 × 810.

The final compressed MP4 was approximately 90 MB.

⸻

25. Compositing and video encoding

Python performed the final assembly of the different visual components.

For the first 624 frames, FFmpeg decoded the previous movie into RGB data.

For the remaining 816 frames, Python loaded the newly rendered café frames.

The PrompTugal.news branding was added during compositing.

Frames were then streamed directly to FFmpeg through a binary pipe.

import sys
for frame_number in range(1440):
    frame = get_frame(frame_number)
    add_branding(frame)
    sys.stdout.buffer.write(
        frame.tobytes()
    )

This allowed FFmpeg to consume the frames immediately, without requiring another complete copy of the assembled raw movie.

Final encoding command

The final encoding process used the following configuration.

python join.py | ffmpeg \
    -f rawvideo \
    -pix_fmt rgb24 \
    -s 1920x810 \
    -r 24 \
    -i - \
    -i finalmix.wav \
    -i eng.srt \
    -map 0:v \
    -map 1:a \
    -map 2:s \
    -c:v libx264 \
    -crf 16 \
    -preset veryfast \
    -threads 7 \
    -pix_fmt yuv420p \
    -c:a aac \
    -b:a 192k \
    -c:s mov_text \
    -metadata:s:s:0 language=eng \
    -disposition:s:0 0 \
    -movflags +faststart \
    Sagres-17-Years.mp4

Encoding decisions

Setting	Reason
H.264	Broad playback compatibility
CRF 16	High visual quality
24 FPS	Cinematic frame rate
1920 × 810	Wide cinematic aspect ratio
YUV 4:2:0	Device compatibility
AAC	Widely supported stereo audio
mov_text	Selectable MP4 subtitles
faststart	Improved progressive playback

⸻

26. Verification and quality control

I generated intermediate contact sheets to inspect several frames simultaneously.

This was particularly useful for identifying camera positioning issues before committing to full renders.

Some of the problems identified and corrected during production included:

* Foreground rocks obscuring the rover.
* Mountains hiding too much of the storm.
* Insufficient geometric detail on the vehicle.
* The rooster’s comb being clipped by the camera.
* Station graffiti extending beyond the camera frame.
* Football scores being cut off.
* The pastry being partially hidden.
* Branding covering Benfica’s name during the final shot.

The final movie was checked using FFprobe.

ffprobe \
    -v error \
    -show_entries \
    stream=codec_name,duration,nb_frames \
    -of csv \
    Sagres-17-Years.mp4

The result confirmed:

Stream	Codec	Duration	Frames
Video	H.264	60 seconds	1,440
Audio	AAC	60 seconds	2,814 encoded audio frames
Subtitles	mov_text	59.7 seconds	27 packets

I also decoded the entire output to check for encoding errors.

ffmpeg \
    -v error \
    -i Sagres-17-Years.mp4 \
    -f null -

The final decode completed successfully.

⸻

27. The actual source code

The following are the working source files created during the different production stages.

They provide a record of how the movie was constructed. They are development scripts with dependencies on intermediate assets and particular execution sequences, rather than a packaged, single-command application.

Geometry and modelling

File	Purpose
model.py⁠￼	Original Blender geometry
rover.py⁠￼	Enhanced rover and station modelling
portugal.py⁠￼	Galo, sardine and graffiti generation

Rendering engines

File	Purpose
film.cpp⁠￼	Original software rasteriser
new.cpp⁠￼	Enhanced terrain, lighting and shadows
pt.cpp⁠￼	Portuguese exterior movie renderer
cafe.cpp⁠￼	Café, astronauts and interior animation

Graphics and animation

File	Purpose
screens.py⁠￼	Football match, VAR and café signage
ptpost.py⁠￼	Exterior compositing and lightning
join.py⁠￼	Final frame assembly

Audio and narration

File	Purpose
sound.py⁠￼	Original atmospheric soundtrack
extra.py⁠￼	Rooster and additional sound effects
voice.py⁠￼	Speech synthesis and narration timing
soundtrack.py⁠￼	Extended soundtrack and final mix
subs.py⁠￼	Subtitle generation
eng.srt⁠￼	English subtitles

These are direct links to the working files in the current workspace, so I recommend downloading any you want to retain.

⸻

28. What the current engine can and cannot do

The rendering engine was designed around this particular production.

It demonstrates several useful capabilities, although it remains a relatively lightweight implementation.

Capability	Current implementation
Procedural 3D geometry	Yes
Animated cameras	Yes
Dynamic objects	Yes
Depth testing	Yes
Perspective-correct textures	Yes
Outdoor shadow mapping	Yes
Procedural terrain	Yes
Atmospheric fog	Yes
Animated materials	Yes
Character animation	Basic procedural rigging
Particle effects	Approximate
Reflections	Simplified shading
Collision detection	Limited
Rigid-body simulation	No
Global illumination	No
Physically based path tracing	No
GPU acceleration	No
Sophisticated facial animation	No
Neural voice synthesis	No
Interactive scene editor	No

The stylised visual appearance comes primarily from the geometric construction, flat material colours, simplified lighting and limited physical simulation.

⸻

29. How I would improve the production system

If we were to develop this into a recurring PrompTugal.news animated series, I would make several architectural improvements.

29.1 A reusable scene description format

Currently, many scene properties are written directly into C++.

I would move these into a JSON or YAML-based scene description.

For example:

episode:
  title: "17 Years of Silence"
  duration: 60
  fps: 24
assets:
  rover:
    model: rover.mesh
  galo:
    model: galo.mesh
  station:
    model: sagres.mesh
shots:
  - id: rover_approach
    start: 0
    end: 6
    camera:
      type: tracking
      target: rover
      offset: [-17, -24, 10]
  - id: sardine_reveal
    start: 11
    end: 17
    camera:
      type: aerial
      altitude_start: 12
      altitude_end: 39
  - id: cafe_reveal
    start: 26
    end: 34
    animation:
      doors: open
  - id: football
    start: 34
    end: 38
    television:
      home: Benfica
      away: Porto
      score: [1, 1]

This would allow new episodes to be created by changing a scene description and reusing the rendering engine.

29.2 A reusable asset library

The existing production already contains the beginnings of an asset collection.

flowchart TD
    A["PrompTugal animation assets"] --> B["Characters"]
    A --> C["Environments"]
    A --> D["Props"]
    A --> E["Audio"]
    B --> F["Galo and astronauts"]
    C --> G["Mars and Café Sagres"]
    D --> H["Rover, coffee and pastries"]
    E --> I["Music, ambience and narration"]

Future assets could include:

* Lisbon trams
* Portuguese fishing boats
* Pastelarias
* Portuguese village squares
* Football stadiums
* Portuguese landmarks
* Additional recurring characters
* Weather reporting environments

29.3 Better rendering

The existing geometry could be adapted for a more sophisticated rendering pipeline.

Improvement	Expected effect
Blender Cycles	More physically realistic lighting
GPU rendering	Faster production
PBR materials	More convincing metal, ceramic and glass
Ambient occlusion	Better contact between objects
Motion blur	Smoother fast movement
Depth of field	More cinematic close-ups
Volumetric lighting	Better storms, dust and interior atmosphere
Skeletal animation	More natural character movement
Neural TTS	More expressive Portuguese and English narration

29.4 Rendering independent shots

I would also make each shot a separate renderable unit.

This would allow a particular scene to be changed without regenerating the entire episode.

For example:

python render.py \
    --episode sagres \
    --shot cafe_reveal

Or:

python render.py \
    --episode sagres \
    --shot football \
    --quality production

These commands illustrate a proposed future interface. The current scripts do not yet implement it.

⸻

30. The bigger opportunity for PrompTugal.news

What I find particularly interesting about this experiment is that it demonstrates the feasibility of programmatic film production.

The movie can be represented as a collection of:

* Source code
* Geometry
* Scene definitions
* Camera movements
* Animation parameters
* Textures
* Dialogue
* Sound effects
* Rendering instructions

This has significant implications for a news organisation that already works with structured data and automated content generation.

Imagine a future production architecture like this.

flowchart TD
    A["Portuguese public data"] --> B["PrompTugal.news editorial system"]
    B --> C["Verified story"]
    C --> D["Narrative generation"]
    D --> E["Structured screenplay"]
    E --> F["Scene generation"]
    E --> G["Voice generation"]
    E --> H["Graphics generation"]
    I["Reusable Portuguese assets"] --> F
    F --> J["3D rendering"]
    G --> K["Audio production"]
    J --> L["Automated video assembly"]
    K --> L
    H --> L
    L --> M["Editorial review"]
    M --> N["Publication"]

The same technology could potentially support several different types of production.

Programme	Concept
Galo em Marte	Recurring Portuguese science-fiction comedy
O Tempo com o Galo	Animated weather forecasts using real data
Portugal em 60 Segundos	Daily animated news summary
O Café das Notícias	Recurring characters discussing current events
Portugal em Dados	Animated explanations of public statistics
A Câmara Municipal do Futuro	Satirical interpretations of local government
Notícias do Ano 2186	Fictional future news based on present-day events

The recurring characters and environments could establish a recognisable visual identity for PrompTugal.news.

A particularly useful aspect is that the source code can be version-controlled, tested, reviewed and modified in much the same way as a software application.

Every episode could have its own repository history, asset versions, rendering settings and production records.

⸻

Final production summary

Metric	Result
Movie	SAGRES — 17 Years of Silence
Duration	60 seconds
Resolution	1920 × 810
Frame rate	24 FPS
Total frames	1,440
Exterior frames	624
New interior frames	816
Principal 3D renderers in final production	2
Galo geometry	21,440 triangles
Rover and station geometry	46,752 triangles
Astronauts	9
Animated football players	22
Narration segments	13
Audio sample rate	48 kHz
GPU required	No
Generative video API required	No
External stock footage	None
External 3D models	None
Final format	MP4

The most significant technical achievement of this experiment is that the movie itself was created as software.

The creative decisions became executable instructions. The characters became reusable geometry. The cinematography became mathematical functions. The soundtrack became signal-processing code. The narrative became a timed sequence of events.

That makes the production reproducible in principle, extendable and potentially automatable.

And it all started with a request to drive a rover across an alien planet.
